# Pre-Registration: Item 13 (Narrowed Accumulators) & Item 14 (Small Adder Trees)

**Timestamp:** Pre-registered before running any synthesis, P&R, or gate-level simulation.
**Directory:** `experiments/log8_narrow_and_tree/`
**Spend:** `$0` (100% local Docker `ghcr.io/librelane/librelane:3.0.17`, `--network none`, Nangate45 45 nm).

---

## 1. Item 13 — Exact Overflow-Free Accumulator Widths (Depth $D \le 16{,}383$)

| Format | Core RTL | Max finite `|term|` | Max `|sum|` at $D = 16{,}383$ | Exact signed width $W$ | Max safe depth at $W$ | Notes |
|---|---|---:|---:|---:|---:|---|
| Log8 Q14 | `r2_pe_log8_core` | `16,384` ($2^{14}$) | `268,419,072` | **29 bits** (`[-2^28, 2^28-1]`) | `16,383` | `D = 16,384` overflows `+2^28` by 1 (`depth_minus_one <= 16,382`) |
| INT8 (`[-127, 127]`) | `pe_int8_booth_core` | `16,129` ($127^2$) | `264,241,407` | **29 bits** | `16,643` | Even full `[-128, 127]` (`max = 16,384`) fits in 29 bits up to `D = 16,383` |
| FP8-E4M3 (exact `r2_4way_tiles.sv`) | `pe_fp8_e4m3_core` (`mag = sh[21:6]`) | `50,176` (`196 << 8`) | `822,033,408` | **31 bits** (`[-2^30, 2^30-1]`) | `21,399` | Raw `m=7` (`57,600`) also fits in 31 bits up to `D = 18,641`; 29 bits overflows at `D = 5,350` |
| FP8-E4M3 Q14-aligned (sensitivity) | `mag = sh[21:8]` | `12,544` (`196 << 6`) | `205,508,352` | **29 bits** | `21,399` | Drops 2 LSBs vs `r2_4way_tiles.sv` to match Q14 peak scale (`<= 2^14`) |

All formats are synthesized, placed, routed, and measured with identical Nangate45 OpenROAD P&R (`PERIOD_NS = 5.0`, `200 MHz`), exact 16-group gate parity, and extracted-parasitic SDF glitch power. Capture-register narrowing (`saved` register per PE, updated on group boundary) is tested apples-to-apples on Log8 and INT8, and the full `64×4` tile + `r2_scale` drain bit-width audit is performed on `hardware/r2_tile/{tile,cluster,vector}.sv`.

---

## 2. Item 14 — Pre-Registered Pass Rule (Small Adder Trees with 4-Context Weight Sharing)

We evaluate Log8 tiles at fixed `16 MACs/clock` and fixed `C = 4` contexts (preserving 4-context weight sharing) across reduction fan-in $K \in \{1, 2, 4\}$ products per output per clock:

- **$K = 1$ (baseline):** $R = 4$ rows $\times C = 4$ contexts $\times K = 1$ lane (`16` accumulators). Reads `4 W + 4 A = 8 B/clk` (`4.0 b/MAC` at 16-MAC tile boundary; `2.125 b/MAC` at 256-MAC `64×4` scale).
- **$K = 2$ (2-way tree):** $R = 2$ rows $\times C = 4$ contexts $\times K = 2$ lanes (`8` accumulators). Reads `4 W + 8 A = 12 B/clk` (`6.0 b/MAC` at 16-MAC tile boundary; `2.250 b/MAC` at 256-MAC `32×4×2` scale).
- **$K = 4$ (4-way tree):** $R = 1$ row $\times C = 4$ contexts $\times K = 4$ lanes (`4` accumulators). Reads `4 W + 16 A = 20 B/clk` (`10.0 b/MAC` at 16-MAC tile boundary; `2.500 b/MAC` at 256-MAC `16×4×4` scale).

### Quantitative Pass Rule

A candidate adder-tree tile ($K \in \{2, 4\}$, 0 `$mul`/`$macc` cells) **PASSES** if and only if **ALL FIVE** criteria hold against its matched accumulator-width $K = 1$ baseline (`tile16_r2_log8_acc29` for 29-bit, `tile16_r2_log8_acc32` for 32-bit):

1. **Verification & Signoff Integrity:** `0` DRC violations, `0` antenna violations, `0` unannotated VCD pins, and `EXACT` bit-for-bit parity across Python golden model, RTL, zero-delay post-route gate netlist, and extracted-parasitic SDF gate simulation.
2. **Timing Gate:** Post-route extracted `Fmax >= 200.0 MHz` (both register-to-register and including ports at `5.0 ns`).
3. **Primary Energy Gate (16-MAC Tile Boundary, Extracted-SDF + Analytic 45 nm SRAM Reads):**
   $$\text{Total}_{K} = E_{\text{tile,SDF}}(K) + \frac{32 + 32K}{16} \times 0.15625\text{ pJ/bit} \le 0.95 \times \text{Total}_{K=1}$$
   (at least **5.0% reduction** in total tile SDF + SRAM read energy per MAC, using `hardware/r2_tile/system_energy.py`'s exact 45 nm SRAM read cost `5/32 = 0.15625 pJ/bit`).
4. **Area Gate:** Post-route standard-cell area strictly lower than the matched $K = 1$ baseline ($\text{Area}_K < \text{Area}_{K=1}$).
5. **Secondary Sensitivity Disclosure (Does Not Override Gate 3):** We also compute and report (a) post-route `fakeram45` SRAM read energy (`171.3528 pJ / 512 b = 0.334673 pJ/bit` from `docs/research/R2_SRAM_PHYSICAL_PNR.json`, both hybrid `fakeram45`-W / analytic-A and all-`fakeram45`), and (b) `64×4`-equivalent 256-MAC tile scaling (`2.125`, `2.250`, `2.500 b/MAC` for $K = 1, 2, 4$). Any candidate failing Gate 3 at the 16-MAC boundary is recorded as **REJECT (primary 16-MAC gate)**, with its 256-MAC scaling result reported transparently as a secondary sensitivity.
