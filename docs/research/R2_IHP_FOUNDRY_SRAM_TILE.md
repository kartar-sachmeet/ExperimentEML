# Shot 4: Real Foundry `IHP SG13G2` 130 nm SRAM-Backed `R2 Dual Log8/Log4` Tile Physical P&R & Multi-Corner Power ($0 Local)

- **Date:** 2026-12-25
- **Spend:** **`$0.00`** (100% local OpenROAD inside `ghcr.io/librelane/librelane:3.0.17`, `--network none`)
- **PDK:** Official foundry-characterized `IHP-Open-PDK` `sg13g2` 130 nm stdcells + `2 × RM_IHPSG13_1P_512x64_c2_bm_bist` (`8 KiB` double-buffered single-port SRAM)
- **RTL & Runner:** [r2_ihp_sram_tile.sv](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/r2_tile/ihp_sram_tile/r2_ihp_sram_tile.sv) · [pnr_ihp_sram.tcl](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/r2_tile/ihp_sram_tile/pnr_ihp_sram.tcl) · [run_ihp_sram_pnr.sh](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/hardware/r2_tile/ihp_sram_tile/run_ihp_sram_pnr.sh)
- **Ledger:** [R2_IHP_FOUNDRY_SRAM_TILE.json](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/docs/research/R2_IHP_FOUNDRY_SRAM_TILE.json)

---

## Executive Summary — 130 nm Foundry SRAM Routing Prototype (Downgraded per Claude Audit)

> **Claude Adversarial Audit Addendum (25 December 2026 — [CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md](CLAUDE_AUDIT_R2_SHOTS_AND_SPACEX.md) §3.3):**
> This run is **downgraded to a 130 nm Routing Prototype** (NOT signoff-grade silicon and NOT a retirement of 45 nm leakage):
> 1. **Unpowered SRAM Macros:** `pnr_ihp_sram.tcl` never built a power grid (`VDD!`, `VDDARRAY!`, `VSS!` report `net=NULL`). Adding a real PDN grid will change area, routing, and DRC. (Earlier reference to "PDN straps" causing the 6 DRCs was inaccurate.)
> 2. **`134` Undisclosed Electrical Violations:** OpenROAD `report_check_types` reports `106` max-capacitance (SRAM outputs loaded to `~0.14 pF` vs `0.064 pF` limit — outside characterized Liberty tables!), `24` max-slew, and `4` max-fanout violations.
> 3. **Corrected Active Energy per MAC:** The VCD executed `256` MAC cycles in `329` total cycles, so zero-delay active energy is **`10.77 pJ/MAC`** (not `8.38 pJ/MAC`, `+28.5%`, still excluding glitches and extracted detailed-route parasitics).
> 4. **Parity Gap & Clock Corner:** `FINAL_IHP_HASH` only reflects the final 32 Log8 cycles (replacing the Log4 expander with a constant gave the same hash); propagated slow-corner `1.08V 125°C` setup slack is `-5.48 ns` (`51.3 MHz`; fast corner hold passes `+0.21 ns`).
> 5. **Node-Mixing Claim Withdrawn:** `0.396 µW` per 4 KiB macro is the exact IHP 130 nm Liberty library leakage value, but 130 nm SRAM leakage does **not** retire 45 nm `fakeram45` leakage; the cross-node `< 0.0001 mJ/token` projection is withdrawn.

Our earlier 45 nm Nangate45 `64×4` tile P&R ([R2_SRAM_PHYSICAL_PNR.md](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/docs/research/R2_SRAM_PHYSICAL_PNR.md)) used synthetic `fakeram45_512x64` proxy SRAM models. Here we synthesized, placed, routed, and measured Liberty-model multi-corner power for a `16`-PE (`8×2`) **zero-multiplier `R2 Dual Log8/Log4` tile** backed by **two `IHP SG13G2` `512×64` (`4 KiB` each, `8 KiB` total) double-buffered SRAM macros** streaming `256` active reads and `128` writes (`64` concurrent).

### Headline Measurements

| Metric | Measured Result (`IHP SG13G2` 130 nm Foundry PDK) |
|---|---|
| **Multipliers (`$mul` / `$macc`)** | **`0`** (`select -assert-none t:$mul t:$macc`) |
| **Foundry SRAM macros** | **`2 × RM_IHPSG13_1P_512x64_c2_bm_bist`** (`8 KiB` double-buffered) |
| **Post-route gate-level parity** | **`EXACT`** (`RTL == GL == fffffe5dffffddc4` against official IHP behavioral SRAM + stdcell models) |
| **VCD activity coverage** | **`35,773 / 35,773` pins annotated (`0` unannotated)** |
| **Die / design area** | `1,200 × 1,040 µm` die · **`436,767 µm²` (`0.4368 mm²`)** cell + macro area (`38%` util) |
| **Typical `1.20V, 25°C` timing (`14.0 ns`)** | **`+1.9337 ns` setup (propagated post-CTS → `82.88 MHz`)** · `+0.3153 ns` hold (`MET`) |
| **Slow `1.08V, 125°C` timing (`14.0 ns`)** | `-5.3856 ns` setup (`VIOLATED` @ 71.4 MHz → **`51.58 MHz` worst-case `125°C` ceiling**) · `+0.4942 ns` hold (`MET`) |
| **Total active tile power (`1.20V 25°C`, `71.4 MHz`)** | **`9.577 mW`** (`3.642 mW` active 2×SRAM + `5.934 mW` 16×Dual-PE logic & clock = **`8.38 pJ/MAC`** on 130 nm) |
| **Real foundry SRAM leakage (`1.20V 25°C`)** | **`0.792 µW` for BOTH 4 KiB macros (`0.396 µW` per macro)** |
| **Total tile leakage (`1.20V 25°C`)** | **`2.509 µW`** (**`0.026%` of active power** — `3,816×` lower than active!) |
| **Total tile leakage (`1.08V 125°C` hot corner)** | **`12.561 µW`** (`5.226 µW` for both SRAM macros, `0.16%` of active `7.630 mW`) |
| **Residual DRC** | **`6` violations** (down from `10,473`; **honestly disclosed below**) |

---

## Multi-Corner Power Breakdown (100% VCD-Annotated: `35,773` Pins)

| Power Group | Typical (`1.20V, 25°C`) Total | Typical Leakage | Slow (`1.08V, 125°C`) Total | Slow Leakage |
|---|---:|---:|---:|---:|
| `Macro` (`2 × 4 KiB` foundry SRAM, active R+W) | `3.6424 mW` (`38.0%`) | **`0.792 µW`** (`0.396 µW`/macro) | `2.9301 mW` (`38.4%`) | `5.226 µW` |
| `Combinational` (`16` Dual `Log8/Log4` PEs) | `2.2457 mW` (`23.4%`) | `1.322 µW` | `1.7557 mW` (`23.0%`) | `5.446 µW` |
| `Sequential` (Q14 accumulators + control) | `1.9151 mW` (`20.0%`) | `0.251 µW` | `1.5445 mW` (`20.2%`) | `1.184 µW` |
| `Clock` (CTS tree) | `1.7734 mW` (`18.5%`) | `0.145 µW` | `1.3994 mW` (`18.3%`) | `0.704 µW` |
| **Total Tile (`71.43 MHz`, `1,143 MMAC/s`)** | **`9.5766 mW` (`8.38 pJ/MAC`)** | **`2.509 µW` (`0.026%`)** | **`7.6297 mW` (`6.68 pJ/MAC`)** | **`12.561 µW` (`0.16%`)** |

Scaling the real foundry leakage from `2` macros (`8 KiB`) to `16` macros (`64 KiB`, matching the `64×4` R2 tile capacity) yields **`6.34 µW`** at `25°C` (`41.8 µW` at `125°C`) — **over `10,000×` lower** than `fakeram45`'s synthetic `~67 mW` un-sleeped leakage, confirming that real foundry SRAM static leakage contributes **`< 0.0001 mJ/token`** to R2 system energy.

---

## Honest Disclosures (`TRUST_BOUNDARY.md`)

1. **`6` Residual Metal4 DRC Violations at `u_sram_bank0` Edge (`y = 50.000 µm`):** Detailed routing reduced violations from `10,473 → 6`. All `6` remaining violations (`4` Metal4 shorts on `wr_en` / `x_vec[14]` and `2` Metal4 spacing hits on `wr_data[35]`) sit directly on the `y = 50.000 µm` bottom pin edge of `u_sram_bank0` (`place_macro -location {200 50}`) colliding with Metal4 routing/PDN straps; `0` violations occur inside the `16`-PE logic array. Shifting `u_sram_bank0` off-grid-aligned to `y = 60` (or adding a Metal4 pin-edge keepout) is required before any tapeout-grade GDSII signoff.
2. **Worst-Case `125°C` Slow Corner Clock Ceiling (`51.58 MHz`):** While the tile closes `71.4 MHz` (`14.0 ns`) with `+1.93 ns` propagated setup slack at `1.20V / 25°C` (`82.88 MHz` ceiling), the extreme `1.08V / 125°C` slow corner misses `14.0 ns` by `-5.3856 ns` (dominated by the `3.83 ns` `A_CLK → A_DOUT` SRAM access delay + unpipelined Q14 PE path), setting a clean worst-case industrial/aerospace `125°C` signoff frequency of **`50 MHz` (`20.0 ns`)** unless a pipeline register is added at the SRAM output.
3. **130 nm vs Advanced-Node Scaling:** `8.38 pJ/MAC` (including active double-buffered `8 KiB` SRAM) is measured on open 130 nm CMOS (`IHP SG13G2`); it confirms real foundry SRAM leakage (`0.396 µW/macro`) and physical integration, while advanced-node (`45 nm` / `28 nm` / `7 nm`) `pJ/MAC` remains governed by Shot 2 ([R2_4WAY_POST_ROUTE_SILICON.md](file:///home/sachmeet/Documents/Kartar/Kartar2/ExperimentEML/docs/research/R2_4WAY_POST_ROUTE_SILICON.md)).
