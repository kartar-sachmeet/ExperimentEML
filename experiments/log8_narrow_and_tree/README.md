# Narrowed Accumulators (Item 13) & Small Adder Trees with 4-Context Weight Sharing (Item 14)

**Date:** 25 December 2026 · **Spend:** `$0` (local Docker `ghcr.io/librelane/librelane:3.0.17`, `--network none`)
**Full Research Report:** [R2_ACCUM_AND_ADDER_TREE_STUDY.md](../../docs/research/R2_ACCUM_AND_ADDER_TREE_STUDY.md) · [Machine-Readable JSON](../../docs/research/R2_ACCUM_AND_ADDER_TREE_STUDY.json) · [Pre-Registration](PREREGISTRATION.md)

## Headline Verdicts

1. **Item 13 — Narrowed Accumulators, Capture Registers & Drain (`ADOPT 29-bit for Log8; matched narrowing preserves Log8 vs INT8 lead`):**
   - Exact worst-case bounds up to depth $D = 16{,}383$: **Log8 Q14** needs **29 bits** (`max |term| = 16,384`), **INT8** needs **29 bits** (`max |term| = 16,129` symmetric / `16,384` full two's complement), and **FP8-E4M3** as implemented in `r2_4way_tiles.sv` (`mag = sh[21:6]`, `max |term| = 50,176`) needs **31 bits** (29-bit FP8 overflows at $D = 5{,}350$ unless `mag` is truncated by 2 LSBs to `sh[21:8]`, `max = 12,544`).
   - Post-route Nangate45 (`200 MHz`, `0` DRC, `EXACT/EXACT` parity, `0/0` unannotated pins): narrowing Log8 from 32b → 29b saves **`-6.52%` area** (`13,284 → 12,418 µm²`), **`-5.56%` zero-delay energy** (`1.5479 → 1.4618 pJ/MAC`), and **`-3.31%` extracted-SDF glitch energy** (`3.6113 → 3.4916 pJ/MAC`), with `+9.9%` `Fmax` (`420.3 → 461.9 MHz`).
   - Giving INT8-Booth the exact same 29-bit treatment (`13,339 µm²`, `1.6595` ZD, `6.0755` SDF) **widens** Log8's lead slightly (`-6.90%` area, `-11.91%` ZD, **`-42.53%` SDF**). Against exact 31-bit FP8-E4M3 (`12,537 µm²`, `1.3806` ZD, `2.9633` SDF), Log8-29b becomes **`-0.95%` smaller** in area while FP8 retains its SDF energy lead (`+17.83%`).
   - In the full `64×4` R2 tile (`hardware/r2_tile/{tile,cluster,vector}.sv`), narrowing both accumulators (`256`) and capture registers (`r2_row.saved[0:3]`, `256`) to 29b plus the 2 `r2_scale` drain lanes (`mag` 32→28b, `acc` 48→44b; Q16 `base`/`y` stay 32b) saves **`1,600` FFs (`-9.31%` of `17,184` routed FFs)**. Note: `depth_minus_one[13:0]` reaches `D = 16,384`, which overflows 29b by `+1` on all-max inputs (`depth_minus_one <= 16,382` for 29b exactness).

2. **Item 14 — Small Adder Trees ($K = 2, 4$) Keeping 4-Context Weight Sharing (`REJECT` on ALL 4 variants against pre-registered rule):**
   - Although $K = 2$ (`8` accumulators) and $K = 4$ (`4` accumulators) slash area (`-23.25%` / `-32.93%`) and zero-delay energy (`-18.00%` / `-27.22%`), **extracted-parasitic SDF combinational glitches jump from `3.01×` ($K=1$) to `3.70×` ($K=2$) and `4.91×` ($K=4$)**, wiping out 100% of the energy gain **even before adding SRAM reads** (`+1.90%` at $K=2$, `+17.28%` at $K=4$)!
   - Including exact 45 nm SRAM read energy (`4 W + 4K A` bytes/clock), total energy is **`+9.20%` worse** ($K=2$, `4.4955` vs `4.1166 pJ/MAC`) and **`+37.43%` worse** ($K=4$, `5.6576` vs `4.1166 pJ/MAC`) at the 16-MAC tile boundary — and **still loses (`+2.25%` / `+17.32%`)** even when activation reads are amortized across a 256-MAC (`64×4`-equivalent) tile!

## Files

- [PREREGISTRATION.md](PREREGISTRATION.md) — Pre-registered quantitative pass rule written before synthesis/P&R.
- [tiles.sv](tiles.sv) — All 15 parameterized and top-level SystemVerilog tile designs (0 `$mul`/`$macc` asserted on all Log8 tiles).
- [model.py](model.py) — Exhaustive bit-width audit, Shot 2 v2 bit-exact stimulus generator (extended to 16 activation lanes), and cycle-accurate golden hash oracle.
- [run_pnr_and_sdf.sh](run_pnr_and_sdf.sh) — Offline Docker (`--network none`) Nangate45 Yosys + OpenROAD P&R + OpenRCX SPEF + zero-delay and extracted-SDF glitch power runner.
- [analyze.py](analyze.py) — Aggregates per-tile JSONs, computes analytic / hybrid / `fakeram45` SRAM totals, evaluates pre-registered gates, and writes `docs/research/R2_ACCUM_AND_ADDER_TREE_STUDY.json`.

## Reproduce

```bash
WORK=/dev/shm/r2-narrow-and-tree bash experiments/log8_narrow_and_tree/run_pnr_and_sdf.sh
python3 experiments/log8_narrow_and_tree/analyze.py /dev/shm/r2-narrow-and-tree
```
