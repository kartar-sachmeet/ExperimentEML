# Tiny Tapeout Official Shuttle CI & IHP 27a Tapeout Submission

**Status (23 December 2026): Official Tiny Tapeout CI (`gds`, `gl_test`, `precheck`, `docs`, `test`, `viewer`) PASSED 100% GREEN on BOTH IHP 27a (`ihp-sg13cmos5l`, 50 MHz) and SKY130 (`sky130A`, 25 MHz). Tile space assigned and revision submitted on `Tiny Tapeout IHP 27a` (`ttihp27a`, closing 8 March 2027).**

![Tiny Tapeout IHP 27a 50 MHz GDS Layout](tt_ihp27a_layout.png)

Machine-readable record: [TT_IHP27A_SUBMISSION.json](TT_IHP27A_SUBMISSION.json) · SKY130 checklist: [TT_SKY130_SUBMISSION.md](TT_SKY130_SUBMISSION.md).

## Official Shuttle Hardening & Precheck Comparison

| Field | **Tiny Tapeout IHP 27a (`ttihp27a`, submitted)** | **Tiny Tapeout SKY 27a (`ttsky27a`, CI-verified)** |
|---|---|---|
| Repository | [kartar-sachmeet/tt-r1-log8-ihp27a](https://github.com/kartar-sachmeet/tt-r1-log8-ihp27a) | [kartar-sachmeet/tt-r1-log8](https://github.com/kartar-sachmeet/tt-r1-log8) |
| Live 3D GDS Viewer | [kartar-sachmeet.github.io/tt-r1-log8-ihp27a](https://kartar-sachmeet.github.io/tt-r1-log8-ihp27a/) | [kartar-sachmeet.github.io/tt-r1-log8](https://kartar-sachmeet.github.io/tt-r1-log8/) |
| Pushed Commit | `ef1e859` | `5f6ad2f` |
| PDK / Process | `ihp-sg13cmos5l` (IHP 130 nm CMOS) | `sky130A` (SkyWater 130 nm CMOS) |
| Top Module | `tt_um_kartar_r1_log8` | `tt_um_r1_log8_reuse` |
| Tile Footprint | `1×1` (`202 × 155 µm`) | `1×1` (`161 × 111.52 µm`) |
| Signed-Off Clock | **`50 MHz` (`20 ns`)** | **`25 MHz` (`40 ns`)** |
| Official `gds` Run | [51332103349](https://github.com/kartar-sachmeet/tt-r1-log8-ihp27a/actions/runs/51332103349) (**PASS**) | [51289819399](https://github.com/kartar-sachmeet/tt-r1-log8/actions/runs/51289819399) (**PASS**) |
| Worst-Corner Setup Slack | **`+5.121 ns`** (`0` violations; `67.2 MHz` ceiling) | **`+6.973 ns`** (`0` violations) |
| Worst-Corner Hold Slack | **`+0.142 ns`** (`0` violations) | **`+0.120 ns`** (`0` violations) |
| Slew / Cap / Lint / Latches | **`0` / `0` / `0` / `0`** | `493` slew / `1` cap / `0` lint / `0` latches |
| Standard Cells / Area | `3,169` cells · `28,941.5 µm²` core · **`77.83%`** util | `2,490` cells · `16,493.3 µm²` cell area |
| Hardware Multipliers | **`0 $mul`** | **`0 $mul`** |
| Post-Layout Power | **`0.460 mW`** (`0.57 µW` leakage; `~217 GOPS/W`) | **`0.264 mW`** (`17.4 nW` leakage) |
| Gate-Level Simulation (`gl_test`) | **PASS** (`50 MHz`, `24s`) | **PASS** (`25 MHz`, `46s`) |
| Official Shuttle Precheck | **`10/10` PASS** (`KLayout SG13CMOS5L DRC`) | **`19/19` PASS** (`Magic + KLayout DRC/LVS`) |

## Key Engineering Lessons Captured

1. **Standard-cell density difference (`ihp-sg13cmos5l` vs `sky130A`):** Although an IHP `1×1` tile is `1.74×` larger in die area than SKY130, `ihp-sg13cmos5l` cells are `3.78 µm` tall (one flip-flop is `48.99 µm²` vs `~20 µm²` on SKY130HD). Default synthesis overflowed Global Placement (`106.74%` with pin padding); switching to `SYNTH_STRATEGY = "AREA 3"` and `PL_TARGET_DENSITY_PCT = 80` closed cleanly at **`77.83%`** utilization with **`0`** electrical violations.
2. **`50 MHz` sign-off headroom:** IHP `ihp-sg13cmos5l` switches cleanly at **`50 MHz` (`20 ns`)** with **`+5.121 ns`** worst-corner slack (`14.88 ns` critical path, `67.2 MHz` slow-corner ceiling), doubling peak dot-product rate from `50 MOPS` to **`100 MOPS`** (`~217 GOPS/W` in 130 nm CMOS) at identical energy/op.
3. **Physical fabrication caveat:** Silicon fabrication, packaging, and RP2040 demo-board bring-up remain pending shuttle completion and chip delivery.
