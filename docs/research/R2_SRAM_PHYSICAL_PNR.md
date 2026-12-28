# R2 Log8 64×4 with synchronous weight SRAM

[Machine-readable results](R2_SRAM_PHYSICAL_PNR.json) · [Baseline](R2_SILICON_ARCHITECTURE.md) · [Run script](../../hardware/r2_tile/run_sram_pnr.sh)

## What was built

The [top](../../hardware/r2_tile/sram_top.sv) uses the FORMAT=0 v2 cluster, 256 Log8 PEs, two pipelined scale lanes and 138 integrated clock gates. Two single-port banks each stripe a 512-bit row over eight 512 × 64 macros. Each bank holds 32 KiB. Yosys checked the elaborated design for inferred multiply and MACC cells before mapping and asserted the physical macro and ICG counts after flattening.

The open-source **ORFS Nangate45 FakeRAM** blocks supply abstract LEF geometry and Liberty timing and power models. No proprietary commercial foundry SRAM compiler or measured R2 silicon was involved. Each block measures 152.570 × 113.400 µm (17,301.438 µm²). The LEF defines 204 signal pins on M3 and VDD/VSS on M4. The 1.1 V, 25 °C Liberty view uses ns, fF and nW leakage. It specifies a rising-edge read with 0.305 ns clock-to-output delay and 0.050 ns setup and hold arcs on address and write data. The [simulation model](../../hardware/r2_tile/fakeram45_512x64_behav.sv) assumes active-high CE, write enable and bit mask, with the read register held on idle and write. Every write uses all 64 mask bits.

The published v2 tests pin the baseline sources by digest. [The patch](../../hardware/r2_tile/sram.patch) applies only in scratch and adds an opt-in synchronous path to the cluster and tile. A read reserves a single entry containing the activation quartet, bank selection, first/last flags and macro outputs. The PE consumes that entry one cycle later. Pending capture can stall consumption and the next request together. A released bank may refill immediately. The write bus carries only loader data. Hold depth fixed through drain, with depth minus one in 0–511. Larger depths block both input handshakes.

### Bit-exact replay

The [testbench](../../hardware/r2_tile/sram_tb.sv) compares every retired pair and overflow flag against the original combinational-read cluster with an independent shadow memory and requests delayed one clock. [The vectors](../../hardware/r2_tile/sram_vectors.py) also check an integer oracle. They use the pinned block-14 real slices, repacked into long bursts. These are sampled proxy workloads. They do not cover all possible inputs.

| Icarus case | Compared 32-bit outputs | Issue clocks overlapping drain |
|---|---:|---:|
| Eight depth-128 bank pairs | 4,096 | 1,008 |
| One depth-512 bank pair | 512 | 128 |

All 4,608 matched. Depth 128 repeats the published 16-beat slices and uses the original scale and scratch schedule shifted by one cycle. Depth 512 interleaves slices in distinct orders in each bank and rotates activations to exercise address bits through bit 8. A separate depth-one test checked another 768 outputs through reuse, blocked drain and overwrite of a bank while its last read was held. It also checked rejection of depth 513.

## Layout and timing

![Routed cell footprints and both SRAM banks](r2_sram_layout.png)

The plot uses final DEF coordinates and LEF footprints on a **1,240 × 1,240 µm** (`1.5376 mm²`) square die. The left bank (Bank 0, mirrored `MY`) faces the right bank (Bank 1, `R0`) across the standard-cell core, with macros snapped to exact 1.40 µm Nangate45 row multiples (`8 µm` X / `10 µm` Y placement halos, 2-site global cell padding, `-routability_driven -timing_driven` placement). M1 followpins and M4 straps connect to an M7 mesh; the dedicated macro grid connects M4 pin stripes to M7. I/O uses M5/M6; signals route on M2–M10 (with M2 `0.50` / M3 `0.40` / M4–M10 `0.25` layer adjustments) and clocks on M4–M10. The 10 ns clock has 100 ps setup and 30 ps hold uncertainty, 0.20–0.75 ns input delays, −0.10–0.75 ns output delays, 50 ps input transition and 5 fF output load.

| Post-route extracted metric (`route.spef`, TT 1.1 V 25 °C) | Value |
|---|---:|
| Die area / summed cell+macro footprint | `1.5376 mm²` (`1,240 × 1,240 µm`) / `568,481.9 µm²` (`38%` util) |
| Logic + CTS area / 16 × `fakeram45_512x64` macro area | `291,658.9 µm²` (`0.2917 mm²`) / `276,823.0 µm²` (`0.2768 mm²`) |
| Components / flip-flops / clock gates / CTS buffers | `191,195` / `17,184` / `138` / `2,328` (`0` `$mul`/`$macc`) |
| Detailed-route wire length / vias / DRC violations | `3,771,791 µm` / `1,200,336` / **`0`** |
| SRAM M3 pin access (`inside` / total) / antenna violations | **`3,264 / 3,264`** / **`0` pin, `0` net** |
| Power grid connectivity (`VDD`, `VSS`) | **100% connected** |
| Setup slack (`WNS` / `TNS`) / Hold slack (`WHS` / `THS`) at 10 ns | **`+3.7181 ns` / `0.00 ns`** · **`+0.0541 ns` / `0.00 ns`** |
| Extracted `Fmax` (register paths & including ports) | **`159.19 MHz`** (`period_min = 6.28 ns`) |
| Post-route electrical limit disclosure (`extract.limits`) | **1** residual internal max-capacitance violation (`_162045_/ZN`, `−3.04 fF`, reduced from `28` pre-ECO via post-`global_route` `repair_design -slew_margin 15 -cap_margin 25` + `repair_timing` + re-`global_route`; `0` slew, `0` fanout, `0` clock-tree violations) |

## Activity and power

The zero-delay gate replay uses the netlist exported from the routed database. Icarus evaluates Liberty cell truth tables. The replay models synchronous memory, DFFs and latch-gated clocks, propagates CTS edges through the buffer network and checks the complete output stream, including tails outside the VCD windows. Each phase concatenates four 128-cycle windows from groups 4–7 at 10 ns. Issue reads bank 0 while writing bank 1. Overlap reads bank 1 while draining bank 0. The added read latency leaves 121 retiring pairs per overlap window. The 484 total pairs in those windows differ from the baseline's 488. Outside the windows the replay still checks all 2,048 pairs.

OpenSTA in this image rejected `report_power -hierarchy` with STA-0562. The flow uses `report_power -digits 6` and `report_power -instances` for all 16 macros. The JSON preserves the groups and individual macro rows. SPEF supplies the routed capacitances. The activity excludes delay-induced glitches. Clock-tree and macro power are included. All **630,690** pins were VCD-annotated (`0` unannotated):

| Phase (`10 ns`, SPEF + VCD, `0` unannotated) | Logic + Clock (`mW`) | 16 Macros dynamic (`mW`) | 16 Macros leakage (`mW`) | Total (`mW`) |
|---|---:|---:|---:|---:|
| Issue (read B0 + write B1) | `44.313` (`39.057` logic + `5.256` clock) | `19.424` | `13.172` | **`76.908`** |
| Overlap (read B1 + drain B0) | `44.818` (`39.220` logic + `5.598` clock) | `17.135` | `13.172` | **`75.128`** |

Post-route logic+clock power (`44.313 mW`) is `+24.5%` above the pre-layout zero-delay synthesis cluster (`35.585 mW`), reflecting real CTS buffers (`2,328`) and routed SPEF wire capacitance. Incremental logic+clock power for the pipelined 2-row drain is only `+0.505 mW`.

## System comparison

The [comparison](../../hardware/r2_tile/sram_system_compare.py) holds the published center8+k2 workload at B=4, T=2,048, HBM2 and 100 MHz. It uses the original v2 issue, drain, cold, tail and scalar counts. The full-capacity model includes 1,564,672 bytes, equivalent to 382 macros. Only 16 were routed. The additional storage, scalar unit and full decoder interconnect were outside this layout. Area uses summed cell footprints plus the original scalar and the full equivalent SRAM area, excluding packing whitespace. This supports a like-for-like comparison with the old area model. It is not a die outline for a full decoder.

| Full-decoder sensitivity (`center8+k2`, B=4, T=2,048, HBM2, 100 MHz) | Area (`mm²`) | Energy (`mJ/token`) | vs Analytic 45 nm Proxy |
|---|---:|---:|---:|
| Published v2 analytic 45 nm proxy ([R2_SILICON_ARCHITECTURE.md](R2_SILICON_ARCHITECTURE.md)) | `6.462` | `18.070` | baseline |
| **Post-route tile + 45 nm low-power foundry SRAM leakage** (`0.55 mW` / 1.56 MB) | **`6.909`** (`+6.91%`) | **`19.078`** | **`+5.58%`** (`−42.4%` vs BF16 `33.131`) |
| **Post-route tile + 40 nm backup SRAM leakage** (`0.009 mW` / 1.56 MB) | **`6.909`** (`+6.91%`) | **`19.008`** | **`+5.19%`** (`−42.6%` vs BF16 `33.131`) |
| **Post-route tile + raw un-sleeped `fakeram45` Liberty leakage** (`314.5 mW` / 1.56 MB) | **`6.909`** (`+6.91%`) | **`59.377`** | **`+228.59%`** (exposes why low-leakage / sleep-gated foundry SRAM is mandatory) |

To avoid double counting, subtract each phase's Macro group before inserting the logic power into the v2 estimator. Retain scalar, DRAM and non-bank SRAM traffic. Replace the old 80 pJ per 512-bit weight and KV access with the measured overlap macro dynamic energy per cycle for reads and the issue-minus-overlap macro dynamic difference for writes. This is an incremental approximation. It includes any difference in read activity and assumes idle banks outside the active tile are clock isolated. Retain the v2 overlap-minus-issue logic approximation per drain pair. Actual depth splitting, extra fills and traffic for matrices deeper than 512 are outside this fixed-schedule sensitivity.

No matched foundry macro leakage was supplied. The foundry-class sensitivities use published standby data scaled by bit count over the whole modeled token time. The [45 nm low-power design](https://doi.org/10.5897/ijps11.1044) reports 1.2 µA at 1.2 V for 32 Kib at room temperature. A [fabricated 40 nm backup SRAM](https://doi.org/10.1109/ASSCC.2018.8579327) measured 47 nW per 64 Kib at 25 °C with specialized IO devices. Treat the latter as an optimistic standby case. Neither establishes active leakage at this tile's operating point. The raw case uses the supplied Liberty value of 823,237 nW per 32 Kib without a standby discount.

## Reproduction

Run from the repository root with Python 3.13, NumPy, pytest, Pillow, Liberation Sans, GNU patch, a static C++17 toolchain and Docker. The full baseline fixture tests also need PyTorch. Supply the pinned R1 array fixture directory containing `log8/real/{vectors,weights,golden}.hex`. The JSON records input and output hashes. Use a fresh scratch directory with several GiB free. Each OpenROAD stage can restart from the preceding ODB.

```bash
export PLATFORM="$HOME/.local/share/r1-array/20261219-eco3"
export MACROS=/tmp/r2-sram-macros R2_FIXTURES=/tmp/s2v2
export WORK=$(mktemp -d /dev/shm/r2-sram.XXXXXXXX)
python -m hardware.r2_tile.sram_vectors "$R2_FIXTURES" "$WORK"
bash hardware/r2_tile/run_sram_pnr.sh verify map floor place cts global route extract
bash hardware/r2_tile/run_sram_pnr.sh replay issue overlap
python -m hardware.r2_tile.sram_report "$WORK"
python -m hardware.r2_tile.sram_system_compare
python -m pytest -q tests/test_r2_tile.py tests/test_r2_sram_pnr.py
```

The flow mounts sources and platform data read-only and runs with Docker networking disabled. Heavy ODB, DEF, SPEF and VCD files remain in scratch. This single-corner experiment leaves multi-corner timing, foundry physical verification, IR drop, EM and silicon validation open.
