# Audit: Track 3 radiation-hard RTL and Tiny Tapeout PIO kit

- **Auditor:** Claude, cold audit of Gemini's build. **Date:** 2026-12-28. **Spend:** $0.
- **Audited report:** [R2_RADHARD_RTL_AND_TT_PIO.md](R2_RADHARD_RTL_AND_TT_PIO.md), regenerated after the fixes below.
- **Machine-readable:** [AUDIT_R2_TRACK3_CLAUDE.json](AUDIT_R2_TRACK3_CLAUDE.json)

## Verdict: `DOWNGRADED_AND_FIXED`

- **Part A: `CONDITIONAL_PASS_NEEDS_ACC_ECC` becomes `PARTIAL_AREA_AND_SPARSE_WEIGHT_SEU_ONLY`.** R2 beats INT8 on area and on 90%-sparse weight upsets. It loses on power at 90% sparsity, and it has no area, power or SEU advantage over saturating FP8.
- **Part B: the kit could not have worked on the board.** It had four blocking defects, all hidden by the simulator. They are fixed and tested in simulation, but nothing has run on hardware.

The original 5 tests passed, and the original PPA numbers reproduced exactly. The problems were in what was measured and modelled.

## Bugs fixed

| # | Where | Defect | Witness | Fix |
|---|---|---|---|---|
| 1 | PIO kit | Does not import on MicroPython: `from __future__`, then `int.bit_length()` | MicroPython 1.29: `ImportError: no module named '__future__'` | Both removed |
| 2 | PIO kit | `selftest_pio` fed SM0 (the clock) first, so each edge sampled stale pins | Submitted RTL returns `(0, 0)`, not `(38001, 38976)` | SM0 fed last (`STEP_PUT_ORDER`) |
| 3 | PIO kit | Wrong board: RP2040 pins, but TT09+ boards use an RP2350B | On the RP2350 map the ASIC gets 0 clock edges, and the kit drives GPIO0, the project-mux enable | `tt_dbv3_rp2350` preset, auto-detect, PIO GPIO base 16 |
| 4 | PIO kit | Raw RP2040 DMA registers. On RP2350 the CTRL fields move, the trigger goes from 0x430 to 0x450 and abort from 0x444 to 0x464 | pico-sdk `rp2350/hardware/regs/dma.h` | Uses portable `rp2.DMA`, which also claims its channels |
| 5 | PIO simulator | Unlimited DMA bandwidth, all FIFOs loaded at once, side-set ignored on stalls. "0 stalls" could not fail | RP2040 datasheet 3.5.1 and 3.5.4.2 | One transfer per clock, datasheet autopull, sequential `put()` |
| 6 | RTL | Double-bit scale errors were flagged, but the corrupted scale still went out. "Fail-Safe%" was computed in Python | Sparse `weights_and_scale` NRMSE 455 before, 0.338 after | Decoder outputs 0 when uncorrectable |
| 7 | RTL | Impossible syndromes (22 to 31) were reported as corrected | 488 of 1,540 triple upsets | Now reported as uncorrectable |
| 8 | RTL | Log8 z127 and Log4 z7 banks reset to `0x00`, which means full scale, not zero | 3 MACs after reset with no weights loaded: `acc = 786432`; INT8 and FP8 give 0 | Reset to the zero code |

A test run with 80 windows also overwrote the 200-window summary that the ledger reads. That is fixed.

## Claims checked

| Claim | Result |
|---|---|
| R2 tiles have 0 `$mul` | **Confirmed.** Asserted in Yosys after `proc; opt` |
| Hamming corrects 22/22 and detects 231/231 | **Confirmed** |
| PPA numbers match the logs | **Confirmed**, reproduced exactly. They are global-route estimates with vectorless power, no detailed route, DRC or hold check |
| INT8 and FP8 are synthesized fairly | **Mostly.** Trimming INT8 widths changes area by 0.3%. `-booth` makes INT8 2.5% smaller, so R2's area lead is about 12%, not 14%. `-booth` makes FP8 worse |
| R2 uses less power than INT8 | **Refuted at 90% sparsity: +11.6%** with real operand activity (1.946 vs 1.744 mW, 3 seeds). When dense it is a tie (-0.8%) |
| R2 beats INT8 on resilience per mW | **Reversed for sparse weight upsets** with that power: 0.408 vs 0.428 |
| 1.57x lower sparse NRMSE than INT8 | **Overstated.** 1.32x, 95% CI 1.28 to 1.36, over 40,000 trials |
| R2 beats INT8 on every metric | **False.** INT8 wins on dense weight upsets (12% lower NRMSE) and critical path |
| R2 is 5.8% faster than FP8 | **Noise.** After the small ECC and reset fix, FP8 is 3% faster |
| R2 ties FP8 on sparse upsets | **Confirmed.** Ratio 1.004, CI 0.999 to 1.009 |
| 68.5x lower full-state median | **Misleading.** Most sparse trials never hit a nonzero weight, and FP8's median is lower than R2's |
| "Full state" injection | **Partial.** Covers 310 of 441 FFs. Activation and control registers are left out |
| Accumulator ECC costs under 1% area | **Refuted.** Built and measured: +3.9% area, +2.1% power |

**Why FP8 ties.** Its zero code `0x00` has the same protection as `0x7F`. One, two or three flips reach at most 0.0045, 0.071 and 0.286 of peak, against 0.0043, 0.068 and 0.273 for Log8.

**Is BER fair?** Yes, it is equal per bit with shared random masks. Two effects to know: `Log4` has half the weight bits, so half the upsets, and FP8's accumulator errors look about 3x smaller because its fixed-point scale is larger.

**Why R2 burns more on sparse weights.** The likely cause is that its zero code is all ones, so a zero weight still toggles the exponent adder and coefficient mux before the final mask. Gating the lane inputs is untested.

## RP2 checklist

- **Instructions:** 4 of 32 resident per mode.
- **50 MHz:** exact at `sys_clk` = 100 MHz (divider 1, two instructions per cycle). 200 MHz would also divide evenly but exceeds both chips' rating. 125 and 150 MHz give 62.5 and 75 MHz, or need a jittery fractional divider.
- **Underrun:** DMA needs 4 transfers per 10 clocks. No underruns with one shared bus master. If one ever occurred, the four state machines would lose lockstep, and nothing detects that.
- **Pins:** match Tiny Tapeout firmware `f2e54eb` for both boards.

## Still open

- No physical board run. Pad slew, board skew and mux delay are not modelled, so the 10 ns setup and hold figures are nominal.
- Tiny Tapeout has no public page for IHP 27a yet. "It ships with the RP2350B board" is inferred from the TT09+ rule and the current firmware.
- The activity-based power is zero-delay and leaves out glitches and the clock tree. Adding an equal clock tree to both tiles would shrink the 11.6% gap to roughly 9%.
- 1,052 of 1,540 triple upsets still miscorrect silently, as in any SEC-DED code.

## Reproduce

```bash
python -m unittest tests/test_r2_radhard_rtl.py
cd experiments/r2_radhard_rtl
python synth_pnr_ihp130.py && python rtl_seu_shootout.py && python audit_probe.py
python ../../hardware/tt_r1_log8_reuse/host/pio_bringup/pio_sim_verify.py
python build_master_ledger.py
```
