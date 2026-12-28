# Direction B Kill-Test: Matched `Log8` vs LUT-Only `FP8-E4M3` & Booth `INT8` PEs on Xilinx UltraScale+ (`0` DSPs)

- **Date:** 26 December 2026 · **Spend:** `$0` (100% local Docker `ghcr.io/librelane/librelane:3.0.17`, `--network none`)
- **Reproducible Script & JSON:** [run_fpga_lut_check.py](../../experiments/log8_narrow_and_tree/run_fpga_lut_check.py) · [R2_FPGA_LUT_PE_CHECK.json](R2_FPGA_LUT_PE_CHECK.json)
- **RTL Under Test:** Matched 16-PE (`4×4` broadcast, stage-0 registered, exact accumulation for $D \le 16{,}383$) tiles from [tiles.sv](../../experiments/log8_narrow_and_tree/tiles.sv)
- **Formal Equivalence Check:** Yosys `equiv_opt -assert booth` **proven** (`Equivalence successfully proven!`) on `pe_int8_booth_w` for both `AW = 29` and `AW = 32` (`booth_formal_equiv_proven = true` for both).
- **Explicit Scope & Tool Caveats:**
  1. **Yosys estimate, NOT Vivado-grade:** `Yosys 0.62` (`synth_xilinx -family xcup -nodsp -flatten`, with and without `-abc9`) emits `CARRY4` primitives rather than native UltraScale+ `CARRY8`, and does not perform Vivado slice packing, placement, routing, or static timing (`Fmax` is unmeasured; only topological `LTP` depth is reported).
  2. **LUT-only (`-nodsp`) is a constraint we chose:** An `INT8` FPGA design on VU47P can also use `DSP48E2` slices; this comparison says nothing about `Log8` vs a DSP-based `INT8` design.
  3. **Fair FP8 match:** Because `Log8`'s LUT coefficients are rounded to `Q14`, **`tile16_fp8_e4m3_q14_acc29`** (`Q14`-aligned 29-bit FP8) is the fair Q14-precision match alongside exact 31-bit `tile16_fp8_e4m3_acc31`.

---

## 1. Matched 16-PE Synthesis Results (`0` DSPs on Every Tile)

### 1.1 `Yosys 0.62 synth_xilinx -family xcup -nodsp -flatten -abc9` (Best LUT Mapping)

| 16-PE Tile (`0` DSPs) | Total LUTs | LUT / PE | CARRY4 | MUXF | FFs | Depth (`LTP`) | `Log8-29b` Savings / Delta |
|---|---:|---:|---:|---:|---:|---:|---|
| **`tile16_r2_log8_acc29`** *(exact `D<=16383`)* | **`2,211`** | **`138.2`** | `224` | `16` | `530` | `132` | baseline |
| **`tile16_fp8_e4m3_q14_acc29`** *(fair Q14 match)* | **`2,222`** | **`138.9`** | `264` | `6` | `530` | `133` | **`-0.5%` LUTs (virtual tie!)**, `-15.2%` CARRY |
| `tile16_fp8_e4m3_acc31` *(exact `31b`)* | `2,426` | `151.6` | `264` | `0` | `562` | `142` | `-8.9%` LUTs (`FP8` `+9.7%`), `-15.2%` CARRY |
| **`tile16_int8_booth_acc29`** *(Yosys `booth` pass, equiv-proven)* | **`2,532`** | **`158.2`** | `192` | `16` | `530` | `127` | **`-12.7%` LUTs** (`INT8` `+14.5%`), `+16.7%` CARRY |
| `tile16_int8_nobooth_acc29` *(no `booth` pass)* | `3,203` | `200.2` | `192` | `0` | `530` | `125` | `-31.0%` LUTs *(weak un-Booth'd baseline)* |
| `tile16_r2_log8_acc32` *(32b)* | `2,319` | `144.9` | `224` | `8` | `578` | `144` | baseline (32b) |
| `tile16_fp8_e4m3_acc32` *(32b)* | `2,464` | `154.0` | `264` | `0` | `578` | `146` | `-5.9%` LUTs (`FP8` `+6.3%`) |
| `tile16_int8_booth_acc32` *(32b, Yosys `booth` pass)* | `2,640` | `165.0` | `192` | `16` | `578` | `139` | **`-12.2%` LUTs** (`INT8` `+13.8%`) |
| `tile16_int8_nobooth_acc32` *(32b, no `booth` pass)* | `3,311` | `206.9` | `192` | `0` | `578` | `137` | `-30.0%` LUTs *(weak un-Booth'd baseline)* |

### 1.2 `Yosys 0.62 synth_xilinx -family xcup -nodsp -flatten` (Default Mapping, No `-abc9`)

| 16-PE Tile (`0` DSPs) | Total LUTs | LUT / PE | CARRY4 | MUXF | FFs | Depth (`LTP`) | Notes |
|---|---:|---:|---:|---:|---:|---:|---|
| `tile16_r2_log8_acc29` | `3,019` | `188.7` | `224` | `1,312` | `530` | `166` | baseline |
| `tile16_fp8_e4m3_q14_acc29` | `3,117` | `194.8` | `280` | `1,109` | `530` | `161` | `+3.2%` LUTs |
| `tile16_fp8_e4m3_acc31` | `3,340` | `208.8` | `280` | `1,223` | `562` | `168` | `+10.6%` LUTs |
| **`tile16_int8_booth_acc29`** *(Yosys `booth` pass)* | **`2,620`** | **`163.8`** | `192` | `358` | `530` | `131` | **beats `Log8-29b` by `-13.2%` without `-abc9`** |
| `tile16_int8_nobooth_acc29` | `3,563` | `222.7` | `192` | `796` | `530` | `129` | `+18.0%` LUTs |
| `tile16_r2_log8_acc32` | `3,109` | `194.3` | `224` | `1,288` | `578` | `178` | baseline (32b) |
| `tile16_fp8_e4m3_acc32` | `3,381` | `211.3` | `280` | `1,230` | `578` | `172` | `+8.7%` LUTs |
| **`tile16_int8_booth_acc32`** *(Yosys `booth` pass)* | **`2,732`** | **`170.8`** | `192` | `366` | `578` | `143` | **beats `Log8-32b` by `-12.1%` without `-abc9`** |
| `tile16_int8_nobooth_acc32` | `3,658` | `228.6` | `192` | `774` | `578` | `141` | `+17.7%` LUTs |

---

## 2. Verdict & Strategic Implication

1. **Against fair Q14-aligned LUT-only `FP8-E4M3` (`0` DSPs):** `Log8-29b` (`2,211` LUTs) and `FP8-Q14-29b` (`2,222` LUTs) are a **tie (`0.5%` gap)** under `-abc9` (exact 31-bit `FP8` is `+9.7%` LUTs). There is **no meaningful Log8 LUT advantage over FP8 at the PE**.
2. **Against formal-equiv Booth LUT-only `INT8` (`0` DSPs) — INCONCLUSIVE (tool-setting-dependent):** With `-abc9`, `Log8-29b` uses `12.7%` fewer LUTs (`2,211` vs `2,532`, with `+16.7%` more `CARRY4` and `LTP` `132` vs `127`). Without `-abc9`, Booth `INT8` uses `13.2%` fewer LUTs than `Log8-29b` (`2,620` vs `3,019`; `2,732` vs `3,109` at 32-bit). Because the LUT-only `Log8`-vs-`INT8` ranking flips depending on the Yosys mapper flag (`-abc9` vs default), the Yosys LUT comparison against Booth `INT8` is **inconclusive** — and DSP-based `INT8` is untested here.
3. **Decision:** Frame our physical AWS F2 `b2_rope` win (`2.05×` faster, `164 ms`, `0` R1 DSPs) honestly as **systems engineering** (RoPE caching + dual-context HBM2 weight sharing), keep **F2 `B=4` on hold**, and focus on Direction A (closing Qwen's exact-integer `Block` accuracy gap).
