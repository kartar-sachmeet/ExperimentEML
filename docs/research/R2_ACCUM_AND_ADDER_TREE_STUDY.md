# Post-Route 45 nm Study: Narrowed Accumulators, Capture/Drain Widths (Item 13) & Small Adder Trees with 4-Context Weight Sharing (Item 14)

**Date:** 25 December 2026 · **Spend:** `$0` (100% local Docker `ghcr.io/librelane/librelane:3.0.17`, `--network none`)
**Artifacts:** [Machine-Readable Ledger](R2_ACCUM_AND_ADDER_TREE_STUDY.json) · [Pre-Registered Pass Rule](../../experiments/log8_narrow_and_tree/PREREGISTRATION.md) · [RTL](../../experiments/log8_narrow_and_tree/tiles.sv) · [Golden Model & Bit-Width Audit](../../experiments/log8_narrow_and_tree/model.py) · [P&R + SDF Runner](../../experiments/log8_narrow_and_tree/run_pnr_and_sdf.sh) · [Analyzer](../../experiments/log8_narrow_and_tree/analyze.py)

---

## 1. Executive Summary & Verdicts

| Item | Question | Verdict | Key Post-Route 45 nm Result (`0` DRC, `EXACT` parity, `0` unannotated pins) |
|---|---|---|---|
| **Item 13** | Do 29-bit accumulators + capture/drain narrowing hold up once INT8 and FP8 get the same treatment? | **ADOPT (29-bit Log8)** | Log8 `32b→29b`: **`-6.52%` area**, **`-5.56%` ZD**, **`-3.31%` SDF** (`3.6113→3.4916 pJ/MAC`), **`+9.9%` Fmax**. Matched `INT8-Booth 29b` (`6.0755 pJ/MAC`) keeps Log8 **`-42.53%` lower SDF** (`-6.90%` area); removing `-booth` (§6) cuts `INT8-29b` to **`5.4212 pJ/MAC`** (`15,753 µm²`), where Log8-29b still beats it by **`-35.59%` SDF** (`-21.17%` area). Exact FP8-E4M3 needs **31 bits** (not 29b; `max |term|=50,176`), flipping Log8-29b `-0.95%` smaller in area (`12,418` vs `12,537 µm²`) while FP8-31b uses **`-15.1%` less SDF energy per MAC** (`2.9633` vs `3.4916 pJ/MAC`). In the `64×4` tile, narrowing accumulators + `saved[0:3]` capture regs + `r2_scale` drain saves **`1,600` FFs (`-9.31%`)**. |
| **Item 14** | Do small Log8 adder trees ($K=2, 4$ products/output/clk) keeping 4-context weight sharing beat 16-PE Log8 once SDF glitches + SRAM reads are included? | **REJECT (all 4 variants)** | Zero-delay energy drops `-18.0%` ($K=2$) and `-27.2%` ($K=4$), **but extracted-SDF combinational glitch multipliers jump from `3.01×` ($K=1$) to `3.70×` ($K=2$) and `4.91×` ($K=4$)**. Raw tile SDF energy is already **worse** (`+1.90%` at $K=2$, `+17.28%` at $K=4$) *before* SRAM reads; adding 45 nm SRAM reads (`4 W + 4K A` B/clk) pushes total energy to **`+9.20%` ($K=2$)** and **`+37.43%` ($K=4$)** at 16-MAC scale (and **`+2.25%` / `+17.32%`** even at 256-MAC `64×4` scale). Area shrinks (`-23.3%` / `-32.9%`), so unpipelined adder trees are an area-only tradeoff that **fails** the pre-registered energy gate. |

---

## 2. Methodology & Shot 2 v2 Reproducibility

All **15** tiles were synthesized with Yosys (`-booth` on INT8 only; NO `-booth` on FP8; `select -assert-none t:$mul t:$macc` on all Log8 tiles), placed and routed through OpenROAD Nangate45 at `200 MHz` (`PERIOD_NS = 5.0 ns`), extracted with OpenRCX (`route.spef`), verified bit-exact against an independent Python golden model ([model.py](../../experiments/log8_narrow_and_tree/model.py)) across RTL, zero-delay post-route gate netlist, and extracted-parasitic SDF gate simulation (`write_sdf -divider / -include_typ`, `iverilog -gspecify -ginterconnect -Ttyp`), and measured with OpenROAD `report_power -digits 6` (`0` unannotated pins on every run). Stimulus lanes `x[0:3]` and `w[0:15]` are bit-for-bit identical to Shot 2 v2 ([gen_matched_vectors.py](../../hardware/r2_tile/r2_4way_pnr/gen_matched_vectors.py)); lanes `x[4:15]` extend the same `t(df=4)` per-column `g=32` distribution for $K = 2, 4$.

*Disclosed tool note (identical to Shot 2 v2):* 100% of extracted cell `IOPATH` delays were back-annotated; `iverilog` reported VPI `intermodpath` skips on some multi-fanout `INTERCONNECT` arcs.

### Reproducibility Check vs Shot 2 v2 ([R2_4WAY_POST_ROUTE_SILICON.json](R2_4WAY_POST_ROUTE_SILICON.json))

| Baseline 32-bit Tile | Shot 2 v2 Area (`µm²`) | This Study Area (`µm²`) | Diff | Shot 2 v2 ZD (`pJ/MAC`) | This Study ZD (`pJ/MAC`) | Shot 2 v2 SDF (`pJ/MAC`) | This Study SDF (`pJ/MAC`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `tile16_r2_log8_acc32` | `13,374` | `13,284` | `-0.67%` | `1.5319` | `1.5479` | `3.6243` | `3.6113` |
| `tile16_int8_booth_acc32` | `14,113` | `14,148` | `+0.25%` | `1.7229` | `1.7420` | `6.1637` | `6.1896` |
| `tile16_fp8_e4m3_acc32` | `12,825` | `12,798` | `-0.21%` | `1.4096` | `1.4151` | `3.0525` | `3.0587` |

Every baseline reproduces Shot 2 v2 within `< 0.7%` area and `< 0.5%` extracted-SDF energy.

---

## 3. Item 13: Exact Accumulator Bit-Width Bounds, Matched Narrowing, Capture Registers & Drain

### 3.1 Exhaustive Worst-Case Bit-Width Audit (All `256 × 256` Input Byte Pairs, Depth $D \le 16{,}383$)

| Format | Core RTL Definition | Max `\|term\|` | Max `\|sum\|` at $D = 16{,}383$ | Exact Signed Width $W$ | Max Safe Depth at $W$ | Max Safe Depth at `29b` | Notes |
|---|---|---:|---:|---:|---:|---:|---|
| **Log8 Q14** | `r2_pe_log8_core` (`coeff <= 16384`) | `16,384` | `268,419,072` | **29 bits** | `16,383` | `16,383` | Overflows `+2^28` by `+1` at `D = 16,384` |
| **INT8 (sym `[-127,127]`)** | `pe_int8_booth_core` | `16,129` | `264,241,407` | **29 bits** | `16,643` | `16,643` | Safe even at `D = 16,384` |
| **INT8 (full `[-128,127]`)** | `pe_int8_booth_core` | `16,384` | `268,419,072` | **29 bits** | `16,383` | `16,383` | Same worst-case bound as Log8 |
| **FP8-E4M3 (finite OCP)** | `pe_fp8_e4m3_core` (`mag = sh[21:6]`) | **`50,176`** | `822,033,408` | **31 bits** | `21,399` | **`5,349`** | **29b overflows at `D = 5,350`!** |
| **FP8-E4M3 (all 256 codes)** | `pe_fp8_e4m3_core` (`m = 7` raw) | **`57,600`** | `943,660,800` | **31 bits** | `18,641` | `4,660` | Still fits cleanly in **31 bits** |
| **FP8-E4M3 Q14-aligned** *(sensitivity)* | `mag = sh[21:8]` (drops 2 LSBs) | `12,544` | `205,508,352` | **29 bits** | `21,399` | `21,399` | Matches Q14 peak scale (`<= 2^14`) |

**Key Audit Finding:** Because `pe_fp8_e4m3_core` in [r2_4way_tiles.sv](../../hardware/r2_tile/r2_4way_pnr/r2_4way_tiles.sv) aligns its `4×4` mantissa product (`p <= 14*14 = 196`) to `sh[21:6] = (p << 8) >> k`, its peak finite magnitude is `50,176` (`~3.06×` larger than Log8's `16,384`), requiring **31 signed bits** (not 29) for zero-change accumulation up to $D = 16{,}383$. We benchmarked *both* the exact 31-bit FP8 (`tile16_fp8_e4m3_acc31`) and a Q14-realigned 29-bit FP8 (`tile16_fp8_e4m3_q14_acc29`) so neither side gets an unexamined advantage.

### 3.2 Matched Post-Route 45 nm Silicon Results (16 MACs/clock, 200 MHz)

| Design (`0` DRC, `0` Antenna, `EXACT/EXACT`, `0/0` Unann) | FFs | Area (`µm²`) | `Fmax` (`MHz`) | Zero-Delay (`pJ/MAC`) | **Extracted-SDF (`pJ/MAC`)** | SDF Mult | Comb SDF Mult |
|---|---:|---:|---:|---:|---:|---:|---:|
| `tile16_r2_log8_acc32` *(baseline)* | `578` | `13,284` | `420.34` | `1.5479` | `3.6113` | `2.33×` | `2.94×` |
| **`tile16_r2_log8_acc29`** *(exact `D<=16383`)* | **`530`** | **`12,418`** (`-6.52%`) | **`461.92`** (`+9.9%`) | **`1.4618`** (`-5.56%`) | **`3.4916`** (`-3.31%`) | `2.39×` | `3.01×` |
| `tile16_int8_booth_acc32` *(baseline)* | `578` | `14,148` | `435.61` | `1.7420` | `6.1896` | `3.55×` | `4.52×` |
| **`tile16_int8_booth_acc29`** *(exact `D<=16383`)* | **`530`** | **`13,339`** (`-5.72%`) | **`464.52`** (`+6.6%`) | **`1.6595`** (`-4.73%`) | **`6.0755`** (`-1.84%`) | `3.66×` | `4.65×` |
| `tile16_fp8_e4m3_acc32` *(baseline)* | `578` | `12,798` | `405.14` | `1.4151` | `3.0587` | `2.16×` | `2.71×` |
| **`tile16_fp8_e4m3_acc31`** *(exact `D<=16383`)* | **`562`** | **`12,537`** (`-2.04%`) | **`419.84`** (`+3.6%`) | **`1.3806`** (`-2.44%`) | **`2.9633`** (`-3.12%`) | `2.15×` | `2.68×` |
| `tile16_fp8_e4m3_q14_acc29` *(2-LSB trunc)* | `530` | `12,162` (`-4.97%`) | `434.78` (`+7.3%`) | `1.3691` (`-3.25%`) | `3.0717` (`+0.43%`) | `2.24×` | `2.79×` |

#### Apples-to-Apples Cross-Format Comparison (Before vs After Matched Narrowing)

| Comparison | Area Delta | Zero-Delay Energy Delta | Extracted-SDF Energy Delta |
|---|---:|---:|---:|
| `Log8 32b` vs `INT8-Booth 32b` | `-6.11%` | `-11.14%` | **`-41.66%`** |
| **`Log8 29b` vs `INT8-Booth 29b`** | **`-6.90%`** | **`-11.91%`** | **`-42.53%`** |
| `Log8 32b` vs `FP8-E4M3 32b` | `+3.80%` | `+9.39%` | `+18.07%` |
| **`Log8 29b` vs `FP8-E4M3 31b` (exact)** | **`-0.95%`** | `+5.89%` | `+17.83%` |
| `Log8 29b` vs `FP8-E4M3 Q14 29b` (2-LSB trunc) | `+2.10%` | `+6.77%` | `+13.67%` |

### 3.3 Capture Registers & Drain Width Audit (`hardware/r2_tile/{tile,cluster,vector}.sv` + Post-Route `cap29` vs `cap32`)

1. **Full `64×4` R2 Tile & Drain Audit (`hardware/r2_tile/`):**
   - **Accumulators (`r2_row`, `tile.sv:24`):** `256` PEs × `(32 → 29)` bits = **`-768` FFs** and 256 narrower adders.
   - **Capture registers (`r2_row.saved[0:3]`, `tile.sv:21,28`):** Every PE owns a dedicated 32-bit capture register (`64 rows × 4 contexts = 256` capture registers = `8,192` FFs — identical in count to the accumulators). Because `saved[b]` only captures `sum`, its top 3 bits are pure sign-extension copies. Narrowing `saved[b]` to **29 bits** saves another **`-768` FFs**, shrinks all 64 `4:1` context muxes (`32b → 29b`), shrinks the `results` bus (`2,048 → 1,856` bits, `-192` wires), and narrows `r2_cluster_v2`'s `32:1` pair-select mux (`64b → 58b`).
   - **Drain (`r2_scale`, `vector.sv:80-134`):** The 2 shared drain lanes accept `dot` (`32 → 29b`). For $D \le 16{,}383$, `|dot| <= 268,419,072 < 2^28`, so unsigned `mag` narrows `32 → 28b` across 4 radix-16 stages (`-32` FFs across 2 lanes), `acc` (`mag × 16b exp_rom`) narrows `48 → 44b` (`-32` FFs across 2 lanes), and `extended` narrows `100 → 96b`. The post-scaled Q16 `base` and `y` outputs **must remain 32 bits**.
   - **Total `64×4` + drain FF savings:** `768 + 768 + 64 =` **`1,600` FFs (`-9.31%` of the `17,184` routed FFs in [R2_SRAM_PHYSICAL_PNR.md](R2_SRAM_PHYSICAL_PNR.md))**.
   - **14-bit `depth_minus_one` edge case:** `r2_tile.depth_minus_one` is `[13:0]` (`0..16,383`, representing depth `1..16,384`). At `D = 16,384`, an all-max positive sum equals `+2^28 = +268,435,456`, overflowing 29-bit signed (`max +268,435,455`) by `+1`. Enforce `depth_minus_one <= 16,382` (hardware or contract check; Qwen-1.5B max depth is `8,960`, Llama-8B max depth is `14,336`), or use 30-bit accumulators if `D = 16,384` must be supported unclipped.

2. **Post-Route 45 nm Capture-Register Verification (16-PE tile with per-PE capture register `saved`, updated on group boundary):**

| Design | FFs | Area (`µm²`) | `Fmax` (`MHz`) | Zero-Delay (`pJ/MAC`) | **Extracted-SDF (`pJ/MAC`)** | Narrowing Delta (Area / ZD / SDF) |
|---|---:|---:|---:|---:|---:|---|
| `tile16_r2_log8_cap32` | `1,090` | `17,063` | `434.04` | `1.7974` | `3.8154` | baseline |
| **`tile16_r2_log8_cap29`** | **`994`** (`-96`) | **`16,054`** | **`453.12`** | **`1.7202`** | **`3.7420`** | **`-5.91%` / `-4.30%` / `-1.92%`** |
| `tile16_int8_booth_cap32` | `1,090` | `18,089` | `409.34` | `1.9996` | `6.5895` | baseline |
| **`tile16_int8_booth_cap29`** | **`994`** (`-96`) | **`16,764`** | **`446.93`** | **`1.8881`** | **`6.2113`** | **`-7.32%` / `-5.57%` / `-5.74%`** |

With capture registers included and narrowed on both formats, `Log8 cap29` still beats `INT8-Booth cap29` by **`-4.24%` area**, **`-8.90%` ZD**, and **`-39.75%` SDF glitch energy** (`3.7420` vs `6.2113 pJ/MAC`).

---

## 4. Item 14: Small Adder Trees ($K = 2, 4$) Keeping 4-Context Weight Sharing

### 4.1 Bandwidth & SRAM Read Energy Accounting ($C = 4$, 16 MACs/clock)

Preserving 4-context weight sharing ($C = 4$) at fixed throughput ($M = R \cdot C \cdot K$) keeps **weight reads/MAC completely invariant** ($R \cdot K = M/C \Rightarrow 2.0\text{ bits/MAC}$), while **activation reads/MAC scale linearly with $K$** because $R$ drops by $K\times$ so each activation vector is re-read $K$ times across row bursts:

| Fan-in $K$ | 16-MAC Shape ($R \times C \times K$) | Accums (16-MAC / 256-MAC) | 16-MAC SRAM Reads (`W + A`, `b/MAC`) | 16-MAC SRAM Energy: Analytic / Hybrid / FakeRAM (`pJ/MAC`) | 256-MAC (`64×4`) Reads (`b/MAC`) | 256-MAC SRAM Energy: Analytic / Hybrid / FakeRAM (`pJ/MAC`) |
|---:|---|---:|---:|---:|---:|---:|
| **$K = 1$** | `4 × 4 × 1` | `16` / `256` | `4 W + 4 A` (`4.0`) | `0.6250` / `0.9818` / `1.3387` | `2.125` | `0.3320` / `0.6889` / `0.7112` |
| **$K = 2$** | `2 × 4 × 2` | `8` / `128` | `4 W + 8 A` (`6.0`) | `0.9375` / `1.2943` / `2.0080` | `2.250` | `0.3516` / `0.7084` / `0.7530` |
| **$K = 4$** | `1 × 4 × 4` | `4` / `64` | `4 W + 16 A` (`10.0`) | `1.5625` / `1.9193` / `3.3467` | `2.500` | `0.3906` / `0.7475` / `0.8367` |

*SRAM read models:* **Analytic 45 nm** (`0.15625 pJ/bit = 5/32`, [system_energy.py](../../hardware/r2_tile/system_energy.py)); **FakeRAM45 post-route** (`0.334673 pJ/bit = 171.3528 pJ / 512 b`, [R2_SRAM_PHYSICAL_PNR.json](R2_SRAM_PHYSICAL_PNR.json)); **Hybrid** (`fakeram45` weight banks + analytic activation SRAM, [sram_system_compare.py](../../hardware/r2_tile/sram_system_compare.py)).

### 4.2 Post-Route 45 nm Silicon + SRAM-Inclusive Total Energy & Pre-Registered Verdict

| Design (`0` DRC, `EXACT/EXACT`, `0/0` Unann) | FFs | Area (`µm²`) | `Fmax` (`MHz`) | ZD Tile (`pJ/MAC`) | **SDF Tile (`pJ/MAC`)** | Comb SDF Mult | **Primary 16-MAC SDF+SRAM(an)** | **Primary Gate (`<= -5%`)** | Secondary 256-MAC SDF+SRAM(an) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `tile16_r2_log8_acc29` ($K=1$, 29b) | `530` | `12,418` | `461.92` | `1.4618` | **`3.4916`** | `3.01×` | **`4.1166`** | baseline | **`3.8236`** |
| `tile16_r2_log8_k2_acc29` ($K=2$, 29b) | `330` | `9,531` (`-23.25%`) | `400.56` | `1.1987` (`-18.00%`) | `3.5580` (**`+1.90%`**) | **`3.70×`** | `4.4955` (**`+9.20%`**) | **REJECT** | `3.9096` (`+2.25%`) |
| `tile16_r2_log8_k4_acc29` ($K=4$, 29b) | `278` | `8,329` (`-32.93%`) | `364.32` | `1.0639` (`-27.22%`) | `4.0951` (**`+17.28%`**) | **`4.91×`** | `5.6576` (**`+37.43%`**) | **REJECT** | `4.4857` (`+17.32%`) |
| `tile16_r2_log8_acc32` ($K=1$, 32b) | `578` | `13,284` | `420.34` | `1.5479` | **`3.6113`** | `2.94×` | **`4.2363`** | baseline | **`3.9433`** |
| `tile16_r2_log8_k2_acc32` ($K=2$, 32b) | `354` | `9,732` (`-26.74%`) | `409.76` | `1.2117` (`-21.72%`) | `3.6541` (**`+1.18%`**) | **`3.79×`** | `4.5916` (**`+8.39%`**) | **REJECT** | `4.0057` (`+1.58%`) |
| `tile16_r2_log8_k4_acc32` ($K=4$, 32b) | `290` | `8,412` (`-36.68%`) | `341.78` | `1.0755` (`-30.52%`) | `4.0804` (**`+12.99%`**) | **`4.86×`** | `5.6429` (**`+33.20%`**) | **REJECT** | `4.4710` (`+13.38%`) |

*Hybrid & all-FakeRAM SRAM sensitivities (29-bit):*
- At **16-MAC boundary:** `K=2` is `+8.47%` (hybrid) / `+15.25%` (FakeRAM); `K=4` is `+34.47%` (hybrid) / `+54.07%` (FakeRAM).
- At **256-MAC (`64×4`) boundary:** `K=2` is `+2.06%` (hybrid) / `+2.57%` (FakeRAM); `K=4` is `+15.84%` (hybrid) / `+17.34%` (FakeRAM).

### 4.3 Why Zero-Delay Misled and Why Item 14 Fails Physically

1. **Glitch amplification in unpipelined adder trees:** Removing half ($K=2$) or three-quarters ($K=4$) of the accumulator flip-flops cuts sequential + clock power dramatically (`1.517 → 1.078 → 0.936 mW` at 29b). Under zero-delay simulation, that produces an apparent `-18%` to `-31%` energy reduction. Under real extracted-parasitic SDF delays, however, feeding `2` or `4` variable-delay table+shift Log8 products into a 1-stage (`K=2`) or 2-stage (`K=4`) carry-propagating adder tree before the accumulator drives combinational power from `9.526 mW` ($K=1$, `3.01×` ZD) up to `10.205 mW` ($K=2$, `3.70×` ZD) and **`12.121 mW` ($K=4$, `4.91×` ZD)** — more than erasing all saved sequential and clock power **even before SRAM reads are counted**.
2. **SRAM activation read penalty compounds the loss:** At the 16-MAC tile boundary, activation reads double ($K=2$, `+0.3125 pJ/MAC` analytic) and quadruple ($K=4$, `+0.9375 pJ/MAC`). Even when amortized across a 256-MAC (`64×4`-equivalent) array (`+0.0195` / `+0.0586 pJ/MAC`), the raw tile SDF glitch deficit alone keeps both $K=2$ (`+2.25%`) and $K=4$ (`+17.32%`) strictly worse than baseline $K=1$.
3. **Why pipelining the tree is not a free fix:** Inserting pipeline registers between the Log8 product stage and the adder tree to suppress glitches would add `16 × 16 = 256` FFs (more than the `200` / `252` net FFs saved by $K=2$ / $K=4$!), or registering after the first 2-input adder would add `8 × 17 = 136` FFs for $K=2$ (`68%` of saved FFs) and `8 × 17 + 4 × 18 = 208` FFs for $K=4$ (`83%` of saved FFs), eliminating most of the area/FF motivation.

---

## 5. Remaining Uncertainties & Limits

- **Single corner & proxy stimulus:** All 15 runs use Nangate45 TT (`1.1 V, 25 °C`) at `200 MHz` with `512` cycles of synthetic heavy-tail `t(df=4)` LLM weights/activations (`g=32`); real layer sparsity patterns and multi-corner PVTs were not swept.
- **`iverilog` SDF interconnect skips:** Consistent with Shot 2 v2, 100% of extracted cell `IOPATH` delays are annotated, while `iverilog` skips some multi-fanout `INTERCONNECT` VPI arcs. Full commercial Verilog-XL/VCS/Xcelium SDF simulation could shift absolute glitch multipliers slightly, though the monotonic jump from `K=1 → K=2 → K=4` is driven by multi-level cell carry-chain depth.
- **Full `64×4` tile P&R not re-run for 29-bit:** The `64×4` `1,600`-FF (`-9.31%`) reduction and `r2_scale` drain narrowing are verified statically on RTL (`hardware/r2_tile/{tile,cluster,vector}.sv`) and physically on 16-PE `cap32` vs `cap29` routed tiles, rather than re-running the multi-hour 16-macro `64×4` SRAM P&R flow.

---

## 6. Addendum (25 Dec 2026): Non-Booth 8-Bit `INT8` Extracted-SDF Check (`R2_INT8_NOBOOTH_SDF_CHECK.json`)

Because our 4-bit shootout ([R2_4BIT_SDF_SHOOTOUT.md](R2_4BIT_SDF_SHOOTOUT.md)) showed that removing Yosys `-booth` cut 4-bit `W4-INT4` SDF energy by `-14.50%`, we re-routed 8-bit `INT8` **without `-booth`** (`acc29`, `acc32`, `cap29`) plus a same-session `tile16_r2_log8_acc29` anchor in the identical Nangate45 Docker + extracted-SDF flow (`0` DRC, `0` antenna, `0` unannotated pins, `EXACT` RTL == ZD == SDF parity; [R2_INT8_NOBOOTH_SDF_CHECK.json](R2_INT8_NOBOOTH_SDF_CHECK.json)):

| Tile (`200 MHz`, Nangate45, `0` DRC/Ant/Unann, `EXACT`) | Area (`µm²`) | `Fmax` (`MHz`) | Zero-Delay (`pJ/MAC`) | **Extracted-SDF (`pJ/MAC`)** | Glitch `×` (Comb `×`) | `Log8-29b` vs Row (SDF) |
|---|---:|---:|---:|---:|---:|---:|
| **`tile16_r2_log8_acc29`** *(anchor, exact repro)* | **`12,418`** | **`461.92`** | **`1.4618`** | **`3.4916`** | `2.39×` (`3.01×`) | baseline |
| `tile16_int8_nobooth_acc29` *(NO `-booth`, better INT8 SDF)* | `15,753` | `432.65` | `1.8335` | **`5.4212`** | `2.96×` (`3.62×`) | **`-35.59%` (`1.55×` lower)** |
| `tile16_int8_booth_acc29` *(`-booth`, §3.2)* | `13,339` | `464.52` | `1.6595` | `6.0755` | `3.66×` (`4.65×`) | `-42.53%` (`1.74×` lower) |
| `tile16_int8_nobooth_acc32` *(NO `-booth`)* | `16,420` | `398.87` | `1.8912` | **`5.6418`** | `2.98×` (`3.70×`) | `-35.99%` (`Log8-32b` `3.6113`) |
| `tile16_int8_nobooth_cap29` *(NO `-booth`, w/ capture)* | `19,238` | `419.86` | `2.0627` | **`5.6635`** | `2.75×` (`3.65×`) | **`-33.93%`** (`Log8 cap29` `3.7420`) |
| **`tile16_fp8_e4m3_acc31`** *(exact `31b`, NO `-booth`, §3.2)* | `12,537` | `419.84` | `1.3806` | **`2.9633`** | `2.15×` (`2.68×`) | **`+17.83%` (`FP8` is `-15.1%` lower!)** |

**Takeaway:** Removing `-booth` cuts 8-bit `INT8-29b` SDF energy by `-10.77%` (`6.0755 → 5.4212 pJ/MAC`) at the cost of `+18.1%` larger area and `-6.9%` lower `Fmax`. **`R2 Log8-29b` still beats the better (non-Booth) 8-bit `INT8` by `-35.59%` SDF energy (`3.4916` vs `5.4212 pJ/MAC`), `-21.17%` area, `-20.27%` ZD energy, and `+6.77%` `Fmax`** (`-42.53%` vs `INT8-Booth`), **while exact 31-bit `FP8-E4M3` (`2.9633 pJ/MAC`) still uses `-15.1%` less SDF energy per MAC than `Log8-29b`** (motivating the pre-registered Centered `FP8-E4M3` control in [CENTERED_FP8_PREREGISTRATION.md](CENTERED_FP8_PREREGISTRATION.md)).
