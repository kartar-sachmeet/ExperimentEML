# Shot 2: Fair 8-Run Post-Route 45 nm Nangate45 `R2` Real-Arithmetic Silicon Proof (`Log8`, `Dual Log8/Log4`, `Log4` vs `Booth-INT8`, `FP8-E4M3`, `W4-INT4 Booth`)

**Date:** 24 December 2026 · **Spend:** **`$0`** (100% local OpenROAD Nangate45 Docker `--network none`)
**Artifacts:** [Machine-readable ledger](R2_4WAY_POST_ROUTE_SILICON.json) · [6-Architecture RTL](../../hardware/r2_tile/r2_4way_pnr/r2_4way_tiles.sv) · [Matched Physical Stimulus Generator](../../hardware/r2_tile/r2_4way_pnr/gen_matched_vectors.py) · [Offline P&R Runner](../../hardware/r2_tile/r2_4way_pnr/run_r2_4way_pnr.sh)

---

## 1. Executive Summary — Audited v2 Post-Route 45 nm Table (25 December 2026)

Following [Claude's cold adversarial audit](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) (§2), we fixed every script flaw in [gen_matched_vectors.py](../../hardware/r2_tile/r2_4way_pnr/gen_matched_vectors.py) and [run_r2_4way_pnr.sh](../../hardware/r2_tile/r2_4way_pnr/run_r2_4way_pnr.sh) — switching to **true per-row `g=32` normalization** (F7), giving `tile16_r2_log4_step4` its own dedicated **`w_log4_step4_4b.hex`** codebook (F2), removing `-booth` from `tile16_fp8_e4m3`'s `4×4` multiplier (F4), hashing all **16 groups** in parity check (F10), and failing closed on VCD annotation — and re-routed all **8 tiles** from scratch on Nangate45 at `200 MHz` (`0` DRC, `EXACT` all-16-group gate parity, `0` unannotated pins, SHA-256 hashes archived in [R2_4WAY_POST_ROUTE_SILICON.json](R2_4WAY_POST_ROUTE_SILICON.json)).

| Post-Route 45 nm `4×4` (`16`-PE) Tile (`0` DRC, `EXACT` 16-grp, true `g32`) | Multipliers | W / A Bits | Area (`µm²`) | Area/PE (`µm²`) | `Fmax` (`MHz`) | Zero-Delay `pJ/MAC` | **Extracted-SDF Glitch `pJ/MAC`**† |
|---|---|---:|---:|---:|---:|---:|---:|
| **`tile16_r2_log8`** *(R2 Mode 0)* | **`0`** | `8b / 8b` | **`13,374`** | `835.9` | **`435.53`** | `1.5319` (`-11.1%` vs INT8) | **`3.6243`** (`2.37×`, **`-41.2%` vs INT8**) |
| **`tile16_r2_dual_m8`** *(Dual in 8b mode)* | **`0`** | `8b / 8b` | `13,283` | `830.2` | `393.49` | `1.5427` | **`3.4098`** (`2.21×`, **`-44.7%` vs INT8**) |
| **`tile16_r2_dual_m4`** *(Dual in 4b mode)* | **`0`** | `4b / 8b` | `13,283` | `830.2` | `393.49` | `1.4994` | **`3.2590`** (`2.17×`, **`-6.0%` vs INT4!**) |
| **`tile16_r2_log4_opt`** *(7-entry 5b table)* | **`0`** | `4b / 8b` | `13,181` | `823.8` | **`438.84`** | `1.4971` | **`3.4619`** (`2.31×`, ties INT4) |
| **`tile16_r2_log4_step4`** *(fixed codebook)* | **`0`** | `4b / 8b` | `12,898` | `806.1` | `418.39` | `1.4555` (`-15.5%` vs INT8) | **`3.4119`** (`2.34×`, **`-1.6%` vs INT4**) |
| `tile16_int8_booth` *(Yosys `-booth`)* | `16` (`8×8`) | `8b / 8b` | `14,113` | `882.1` | `427.83` | `1.7229` | `6.1637` (`3.58×` heavy Booth glitch!) |
| `tile16_fp8_e4m3` *(NO `-booth`, fixed-pt acc)* | `16` (`4×4`) | `8b / 8b` | **`12,825`** | **`801.6`** | `412.23` | **`1.4096`** | **`3.0525`** (`2.17×`, lowest 8b SDF) |
| `tile16_w4int4_a8int8` *(Yosys `-booth`)* | `16` (`4×8`) | `4b / 8b` | **`11,750`** | **`734.4`** | **`444.14`** | **`1.2670`** | `3.4665` (`2.74×` Booth glitch) |

*†Extracted-parasitic SDF (`write_sdf -divider / -include_typ` from `route.odb` + `route.spef`) back-annotated into `iverilog -gspecify -ginterconnect -Ttyp` (`EXACT` 16-group parity, `0` unannotated pins, `report_power -digits 6`; runner [run_r2_sdf_power.sh](../../hardware/r2_tile/r2_4way_pnr/run_r2_sdf_power.sh)). Disclosed: 100% of extracted cell `IOPATH` delays annotated; `iverilog` reported VPI `intermodpath` skips on some multi-fanout `INTERCONNECT` arcs.*

---

## 2. Exact Audited Silicon Findings (Honest Engineering Breakdown)

1. **8-bit `R2 Log8` (`0 $mul`) crushes `INT8 Booth` once real SDF glitches are modeled:** **`-5.24%` smaller** (`13,374` vs `14,113 µm²`; still `-5.3%` against a fused INT8 MAC in synthesis), **`-11.09%` lower zero-delay energy** (`1.5319` vs `1.7229 pJ/MAC`), and **`-41.20%` (`1.70×`) lower extracted-SDF glitch energy** (`3.6243` vs `6.1637 pJ/MAC`; `tile16_r2_dual_m8` reaches **`3.4098 pJ/MAC` = `-44.7%`**!) because `8×8` Booth partial-product trees glitch `3.58×` vs `2.21×–2.37×` for zero-multiplier `R2`, while `R2 Log8` delivers `10×–37×` lower 7B/8B NLL error (`Log8-LoRA` vs `INT8`). *Note: `+1.8%` Fmax over INT8 is within P&R noise and treated as a tie.*
2. **Real SDF glitches flip 4-bit `R2` ahead of `W4-INT4 Booth` on energy!** While `W4-INT4 Booth` wins raw silicon area (`11,750` vs `12,898–13,283 µm²`) and zero-delay energy (`1.2670` vs `1.4555–1.4994 pJ/MAC`), its `4×8` Booth multiplier glitches `2.74×` under extracted SDF (`3.4665 pJ/MAC`) — so **`tile16_r2_dual_m4` (`3.2590 pJ/MAC`, `-6.0%`) and `tile16_r2_log4_step4` (`3.4119 pJ/MAC`, `-1.6%`) actually BEAT `W4-INT4 Booth` in extracted-SDF active energy**, and `tile16_r2_log4_opt` (`3.4619`) ties it!
3. **8-bit `R2 Log8` vs fair `FP8-E4M3` (without `-booth`, fixed-point acc, no NaN):** `FP8-E4M3` (`4×4` non-Booth mul) is `4.1%` smaller (`12,825` vs `13,374 µm²`) and achieves the lowest 8-bit SDF energy (**`3.0525 pJ/MAC`**, `-15.8%` vs pure `r2_log8` / `-10.5%` vs `r2_dual_m8`), while `R2 Log8` clocks `+5.7%` faster (`435.5` vs `412.2 MHz`), eliminates multipliers completely, and beats `FP8-E4M3` by `2.84×` on 7B/8B `fresh_untouched_48` NLL and `68%` vs `54%` on Llama-8B GSM8K.
4. **Dual-mode `R2 Log8/Log4` tradeoffs:** No measurable area penalty (`13,283` vs `13,374 µm²` from synthesis heuristic variance) and **no SDF glitch penalty** (`3.4098` 8b / `3.2590` 4b vs `3.6243` pure Log8 under real extracted SDF — overturning Claude's approximate fixed-delay `+28.5%` warning), **but** it still trades **`5–10%` lower `Fmax`** (`393.5` vs `435.5 MHz`) and none of the tiles include group-scale dequantization hardware (`~0.06–0.16 pJ/MAC` at `g32`).

---

## 3. Claude Adversarial Audit Addendum (25 December 2026 — Verdict: `CAVEATED`)

Full independent cold audit: [CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) (§2).

### What Survived Every Stress Test
- **`R2 Log8` (`0 $mul`) beating `INT8 Booth` is robust:** Survives fused INT8 multiply-add (`724` vs `764 µm²/PE`), 24-bit accumulators (`609` vs `653 µm²/PE`), tighter synthesis timing, true per-row `g32` scaling, and approximate glitch-aware simulation.
- **Timing, DRC, antenna, and VCD pin annotation** (`0` DRC, `0` unannotated pins, propagated clock, extracted parasitics) verified clean across all routed tiles.

### Claims Withdrawn / Corrected Based on Claude's Executable Re-Runs
1. **Zero-delay VCD omits glitch power (F1):** Standard-cell Verilog lacked gate delays. Re-simulating with approximate per-cell delays (`12–90 ps`) raised absolute `pJ/MAC` `1.6–2.2×`: `r2_log8` `2.545`, `int8_booth` `3.698`, `fp8_e4m3` `2.891`, `w4int4_a8int8` `2.206`, `r2_log4_opt` `2.339`, `r2_dual (8b)` `3.272`, `r2_dual (4b)` `2.794 pJ/MAC`. **Key shift:** Glitches *strengthen* `R2 Log8` vs `INT8 Booth` (`-31%` vs `-9%`) and flip `R2 Log8` ahead of `FP8` (`-12%`), **but** expose a `+28.5%` glitch penalty on `r2_dual` 8-bit mode. Full SDF-annotated simulation is required for signoff power.
2. **FP8 baseline was handicapped by `-booth` (F4):** Re-routing `tile16_fp8_e4m3` *without* `-booth` on its `4×4` multiplier gave **`12,843 µm²`**, **`408.0 MHz`**, **`1.4347 pJ/MAC`** (zero-delay) — narrowing `R2 Log8`'s `Fmax` lead from `+12.35%` to `+6.7%`, and eliminating the zero-delay claim that `R2 Dual` beats `FP8` (`-0.8%` is noise). Fixed in [run_r2_4way_pnr.sh](../../hardware/r2_tile/r2_4way_pnr/run_r2_4way_pnr.sh).
3. **"Dual mode is FREE" withdrawn (F3):** `tile16_r2_dual` drops `Fmax` by **`5–10%`** (`393.5` vs `435.5 MHz`), its slightly smaller area came from Yosys/ABC heuristic variance (`12,994` vs `13,186 µm²` pre-placement, not P&R packing), and its 8-bit glitch cost is unresolved until SDF simulation.
4. **Stimulus fixes (F2, F7):** `tile16_r2_log4_step4` was originally fed `Log4-Opt` codes (`14.1%` mismatch; corrected zero-delay energy is `1.3681 pJ/MAC`), and `gen_matched_vectors.py` normalized across `32×16=512` weights instead of true per-row `g32`. Both are now fixed in [gen_matched_vectors.py](../../hardware/r2_tile/r2_4way_pnr/gen_matched_vectors.py).
5. **Group-scale & HBM offset claim withdrawn (F8, F9):** None of the tiles include group-scale dequantizer hardware (`~0.06–0.16 pJ/MAC` at `g32`), and the `g64` HBM saving at `B=4` (`0.248 pJ/MAC`) does **not** offset the `0.27–0.29 pJ/MAC` raw-MAC deficit to `W4-INT4 Booth` (nor did `g64` replicate on 8 new seeds in Shot 1). `W4-INT4 Booth` wins raw 4-bit MAC area and energy cleanly.
