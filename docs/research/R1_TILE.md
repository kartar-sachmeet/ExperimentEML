# R1 standalone compute tile · 18 December 2026

**Latest result** — The [incremental ECO](#incremental-capacitance-eco) passed the reported routing, antenna, electrical and timing checks at one typical corner. At an assumed 200 MHz the extracted vectorless estimate is 52.19 mW. No fabrication signoff or measured workload power is claimed.

[RTL](../../hardware/r1_tile/tile.sv) combines a register file, sequencer and held response with the three [matched dot lanes](../../hardware/r1_local/pe.sv) and the [fused Signed4 lane](../../hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v). This experiment stops at a single row reduction. It has no host, DMA, model scheduler, encoders, SRAM macro, backward pass or complete four-branch Signed4 layer.

## Interface and cycles

Sample on rising edges. Synchronous active-high reset abandons the operation and invalidates all pairs. Transfer a request when both req_valid and req_ready are high. With run low, write the x,w pair at index without a response. With run high, reduce addresses 0 through index inclusive (N = 1..16). A missing word gives an immediate error response with zero result. The caller owns encoding and must reload when changing formats. Reuse and partial updates are allowed. No requests transfer while busy or while a result waits for rsp_ready. Consume result and error only with rsp_valid. The default FORMAT=4 samples op and minus at launch. FORMAT=0..3 fixes op at synthesis.

| op | Low bits of each operand | Signed 34-bit result |
|---|---|---|
| 0 | Log8, sign and seven-bit magnitude, zero reserved, 1/8 octave | Sign-extended Q14 dot |
| 1 | Signed INT8 scaled by 128 | Sign-extended Q14 dot |
| 2 | Normal or zero BF16, magnitude at most one | Sign-extended Q14 dot, products truncated toward zero |
| 3 | Signed Q10.22 | Q12.22 log-sum-exp of w+x, or w−x when minus is high |

Dot lanes share the [local PE assumptions](R1_LOCAL.md). The direct build asserts response valid N+1 clocks after launch, or N+2 with PE_PIPE. The fused branch scans the maximum, replays the local terms, counts returning exponentials even during issue, and launches the logarithm on the completed sum. Its latency is 2N+9 clocks. Loading N fresh pairs costs N additional transfers. These figures exclude host stalls. Dot lanes free-run in the runtime build. No operand isolation or clock gating was added.

## Simulation

[Tests](../../tests/test_r1_tile.py) with [cycle checker](../../hardware/r1_tile/check.cpp) passed on Verilator 5.054. Runtime direct and pipelined builds checked 5,731 and 5,878 clocks. Pipelined fixed builds checked 2,658 clocks per dot variant and 2,857 for LSE. Cases include every length, out-of-order stores, a hole, conflicting requests, stalled results, mid-operation reset and reuse. The same 32 deterministic pairs of 16-element float vectors passed through the existing accuracy encoder for all three dot formats. Dot results matched their respective integer references exactly. Both LSE signs, repeated terms and a result exceeding signed 32 bits were exercised. Maximum observed difference from rounded double precision was one Q22 LSB with an eight-LSB test threshold. These sampled comparisons establish neither a global error bound nor model quality. The build suppresses Verilator width warnings for the reused RTL.

## Cell mapping

[Local mapping](../../hardware/r1_tile/map.sh) uses Yosys 0.69, ABC and the pinned Nangate45 typical Liberty from the earlier PE study. PE_PIPE is enabled. The ABC target is 1,000 ps with BUF_X1 drive, 5 fF load and no wire load. All five estimates miss that target. These combinational estimates exclude clock and physical effects.

| FORMAT | Cell area µm² | DFF_X1 | ABC ps |
|---|---:|---:|---:|
| Log8 | 3450.286 | 370 | 1090.05 |
| INT8 | 3693.410 | 369 | 1093.80 |
| BF16 | 6000.694 | 626 | 1608.62 |
| LSE | 27202.756 | 1719 | 2937.74 |
| Runtime | 29822.590 | 1868 | 2997.09 |

Fixed builds keep the same depth and protocol. Synthesis removes unused operand bits, leaving 256 stored bits for Log8 and INT8, 512 for BF16 and 1024 for LSE and runtime. ROMs map to logic. Fixed Log8 uses 6.58% less area than INT8 here. Pre-synthesis checks found no multiply or multiply-accumulate operators in the fixed Log8 and LSE builds. The runtime tile includes multipliers. No mapped-netlist equivalence check was run.

## Fixed modes through global routing

**Log8 occupied 5.66% less cell area than INT8 but had 4.50% higher estimated power.** The [fixed-mode results](../../hardware/r1_tile/reports/fixed/results.json) cover the same pinned Nangate45 typical library, 5 ns clock, I/O constraints, uncertainty, floorplan utilization target, grid, CTS and routing settings as the runtime experiment. Netlist hashes matched the four original PE_PIPE builds. The flow ran one OpenROAD process at a time, with two floorplanning threads and four for each subsequent stage.

| Fixed tile | Cell area µm² | Global wire µm | Clock sinks | Setup ns | Hold ns | Vectorless mW |
|---|---:|---:|---:|---:|---:|---:|
| Log8 | 3,500 | 29,437 | 370 | +3.2200 | +0.0469 | 3.645 |
| INT8 | 3,710 | 32,772 | 369 | +3.1745 | +0.0418 | 3.488 |
| BF16 | 6,067 | 55,230 | 626 | +2.7920 | +0.0234 | 4.444 |
| Forward LSE | 27,399 | 458,835 | 1,719 | +1.6066 | +0.0179 | 51.152 |

Areas are rounded cell sums after global routing. Each floorplan sizes its core to its own mapped area. OpenROAD placed 113 pins per tile but reported 51, 51, 35 and 2 pins without sinks respectively because synthesis pruned unused inputs. BF16 stores twice as many operand bits as the eight-bit modes. LSE stores four times as many and includes lookup logic. These are complete tile comparisons, including the effects of storage width.

All four legal placements initially failed hold by 42.0, 42.1, 41.7 and 41.7 ps in table order. CTS and timing repair restored positive slack. LSE had just 4.5 ps hold slack after CTS and needed 62 more buffers to target the 30 ps pre-route repair margin. The final global-route estimates show zero setup and hold TNS, zero routing overflow and no reported slew, capacitance or fanout violations. VDD and VSS connectivity passed. The worst setup paths in both eight-bit builds ran from rst to rsp_valid. Their slacks do not establish a difference in arithmetic speed. All four worst hold paths started at an operand input and depend on the external delay assumption.

Power uses global-route RC and the same 0.1 transitions per cycle, duty 0.5, reset-inactive model. Log8 combinational power was 2.270 mW versus 2.066 mW for INT8. Its lower sequential estimate did not offset that difference. The table uses OpenSTA's total row. For LSE, summing the displayed groups gave 0.000116 mW more than the total, below the precision shown here. No workload trace, detailed routing or extracted parasitics were used for these fixed modes. Zero global overflow cannot establish detailed routability. The runtime baseline also had clean global electrical checks before extraction exposed nine capacitance failures.

### Work per reduction

The [fixed RTL replay](../../hardware/r1_tile/reports/fixed/work.txt) checked every N from 1 through 16 with response-ready high, immediate reuse and a fresh reload. The three dot tiles each accept N products, then drain and capture the result. LSE visits N terms for the maximum and N for shifted exponentials, then finalizes one logarithm. A launch interval includes the response transfer and the next launch edge. Reloading adds one write per operand pair.

| Mode | Launch to valid | N=16 valid | N=16 resident launch interval | N=16 with reload |
|---|---|---:|---:|---:|
| Log8 | N+2 | 18 | 20 | 36 |
| INT8 | N+2 | 18 | 20 | 36 |
| BF16 | N+2 | 18 | 20 | 36 |
| Forward LSE | 2N+9 | 41 | 43 | 59 |

These are no-stall RTL clocks. At 5 ns per clock the resident intervals would be 100 ns for a dot and 215 ns for an LSE. The reductions compute different functions, the dot encodings have different errors and the vectorless model does not reproduce the tested transactions. The power and cycle columns cannot establish matched workload energy. [Reproduction steps](#reproduce-the-fixed-mode-comparison) use a fresh scratch tree. This run used `/dev/shm/r1-comparison-01`.

## Gate-level activity at 200 MHz

On the [matched test rows](../../tests/test_r1_tile.py), **Log8 used an estimated 3.38% less energy per reduction with four uses per load and 1.46% less with reloads** than INT8. The ordering reverses the synthetic vectorless result above. The small differences apply to this pattern of operand reuse and these encoded values. They do not establish a general energy advantage.

| Policy | Fixed mode | Clocks per reduction including loads | Average mW | Estimated pJ per reduction |
|---|---|---:|---:|---:|
| Four uses per load | Log8 | 24 | 1.0000 | 120.00 |
| Four uses per load | INT8 | 24 | 1.0349 | 124.19 |
| Reload every use | Log8 | 36 | 0.9333 | 168.00 |
| Reload every use | INT8 | 36 | 0.9471 | 170.48 |

[Workload generation](../../hardware/r1_tile/activity_vectors.py) reads the existing seeded fixture's 32 matched rows of 16 pre-encoded pairs. Both schedules execute each row four consecutive times in the same order. Reuse loads a row once and launches four reductions while the data remain resident. Reload rewrites the same pairs before every launch. Each launch occupies 20 clocks, including response transfer. The respective 3,072 and 4,608 clock windows include all stores, giving 15.36 and 23.04 µs at 5 ns per clock. Reset and a single warmup with the last row are excluded. Response-ready stays high. The [gate testbench](../../hardware/r1_tile/activity_tb.sv) drives requests 200 ps after the falling edge and samples 200 ps after the rising edge. All 512 measured responses matched their format-specific integer references with the expected cycle, ready and error behavior.

[OpenSTA reports](../../hardware/r1_tile/reports/activity/power.txt) use the fixed global-route ODBs, propagated clocks and original RC and I/O assumptions. The [machine-readable results](../../hardware/r1_tile/reports/activity/activity.json) include internal, switching and leakage components. For four uses per load, Log8 reduced estimated switching power from 0.3664 to 0.3215 mW while internal power rose from 0.5935 to 0.6104 mW. Reload had lower average power for both tiles but took 50% more cycles per reduction. Energy here is total mW times elapsed ns divided by 128. Reuse includes its amortized load cost. No external memory, encoding, scaling or host energy is counted.

### Switching coverage and limits

The [coverage audit](../../hardware/r1_tile/activity_report.py) matched the OpenSTA VCD annotation names against every non-supply instance pin and top-level port from the ODB. Annotation covers static pins too. For both policies the following counts held.

| Mode | Instances | Cell pins annotated | Ports annotated | Cell pins that changed | Clock sinks |
|---|---:|---:|---:|---:|---:|
| Log8 | 1,767 | 6,394 / 6,394 | 113 / 113 | 5,854 | 370 |
| INT8 | 1,988 | 7,080 / 7,080 | 113 / 113 | 6,802 | 369 |

Each trace had zero unannotated pins. Every clock sink had two edges per measured cycle. No monitored signal pin had X or Z. The synthesized Verilog contains unused holes in internal buses, which are excluded from the pin check. Timestamps were shifted to start at zero. No vectorless input defaults were substituted for the traces.

Icarus ran zero-delay gate logic from the pinned typical Liberty via Yosys. The VCD captures simulated switching, without SDF or realistic path-delay glitches. OpenSTA estimated power from that activity with global routing parasitics. Neither fixed tile had a detailed route or extracted SPEF. Log8 and INT8 encode the same real operands differently. This is a small deterministic hardware exercise without matched model quality, application traffic or measured silicon energy.

## Four-mode gate replay

The extended run adds a BF16 dot and **one forward Signed4 log-sum-exp branch** to the same 32 normalized rows. It reproduces the earlier Log8 and INT8 numbers. Each mode ran 128 reductions per policy. The [full results](../../hardware/r1_tile/reports/four/activity.json) use the same 200 MHz clock, post-CTS global-route databases, activity window and zero-delay assumptions as the eight-bit comparison above.

| Mode | Uses per load | Clocks per reduction | Average mW | Estimated pJ per reduction |
|---|---:|---:|---:|---:|
| Log8 | 4 | 24 | 1.0000 | 120.00 |
| INT8 | 4 | 24 | 1.0349 | 124.19 |
| BF16 | 4 | 24 | 1.7623 | 211.47 |
| Forward LSE | 4 | 47 | 7.5140 | 1,765.80 |
| Log8 | 1 | 36 | 0.9333 | 168.00 |
| INT8 | 1 | 36 | 0.9471 | 170.48 |
| BF16 | 1 | 36 | 1.6350 | 294.30 |
| Forward LSE | 1 | 59 | 6.7669 | 1,996.25 |

The fixture supplies 16 float32 x values and 16 float32 weights per row. It divides each vector by its own maximum absolute value. Log8 uses signed 1/8-octave codes. INT8 rounds 128 times each normalized value and clips to [−128, 127]. BF16 rounds to nearest with ties to even. Each dot multiplies 16 pairs and accumulates in signed fixed point with 14 fractional bits. BF16 truncates each product toward zero at that scale.

For LSE, the runner records those same normalized float32 operands at the encoder boundary and independently rounds them to signed Q10.22. The branch computes log(Σ exp(wᵢ + xᵢ)) using a maximum pass, a second pass over 16 terms and a final logarithm. The minus branch, other Signed4 branches and backward pass are outside this trace. LSE takes 43 clocks between launches, plus four or 16 store clocks per reduction. The windows are 6,016 and 7,552 clocks. **A dot and an LSE are different units of work.** Equal input rows do not make their energy a measure of relative model efficiency.

### Exact and numerical checks

All 1,024 measured gate responses per run matched the format-specific references exactly. [Verilator checks](../../hardware/r1_tile/reports/four/rtl.txt) also matched with zero tolerance. Their cycle counts include reset and one warmup reduction per trace, which are excluded from power. BF16 was also checked using integer mantissa products and exponent shifts.

The [forward reference](../../hardware/r1_tile/activity_reference.py) computes the rounded byte contributions for log₂(e), reconstructs the interpolation coefficients from mathematical functions, accumulates with ten guard bits, then normalizes and interpolates the logarithm. It does not read the RTL tables. A separate check matched all 1,024 byte-table entries and five offsets in each of 1,024 exponential and 1,024 logarithm segments. Exact agreement with this integer algorithm is distinct from accuracy against the real-valued function. On the 32 encoded rows, the integer reference matched rounded FP64 LSE on 17 rows, differed by one Q22 unit on 14 and by two units on one. The [per-row differences and normalized input hash](../../hardware/r1_tile/reports/four/reference.json) describe this sample only.

### Coverage and reproducibility

[BF16 and LSE power logs](../../hardware/r1_tile/reports/four/power.txt) show zero unannotated pins. BF16 covered 3,041 instances, 11,075 cell pins and 113 ports. LSE covered 18,932 instances, 68,804 cell pins and 113 ports. In each policy, 9,552 BF16 and 64,185 LSE cell pins changed. The audit checked all 626 and 1,719 clock sinks respectively, with two transitions per clock and no unknown or high-impedance values on monitored pins.

Two fresh runs used `/dev/shm/r1-four-01` and `/dev/shm/r1-four-02`. The [repeat hashes](../../hardware/r1_tile/reports/four/repeat.json) cover the gate netlists and all eight waveforms with creation dates removed. The power and annotation logs matched byte for byte. [Reproduction commands](#replay-all-four-fixed-modes) retain the original two-mode workflow. These are simulation-based estimates, without extracted fixed-mode wiring, delay-driven glitches, external traffic costs or model-level accuracy controls.

## Placement map

![OpenROAD standard-cell placement by cell type](r1_tile_placement.png)

[Plot the global-route DEF](../../hardware/r1_tile/plot_placement.py) with Pillow and Liberation Sans using `python hardware/r1_tile/plot_placement.py "$TILE_DIR" placement.png`. Colors classify standard-cell masters. The drawing omits routing. [Global-route power report](r1_tile_global_power.txt).

## Initial floorplan

[OpenROAD floorplan](../../hardware/r1_tile/floorplan.tcl) uses the runtime netlist. OpenSTA rejected signed declarations, so the script removes signed qualifiers on structural wire and port declarations in a scratch copy. With 50% target utilization, square aspect and 5 µm margins, the die is 254.225 µm square. OpenROAD snapped the lower core corner to (5.130, 5.600) µm. The resulting 59,428.656 µm² core contains 174 rows of 1,284 sites, 20,773 instances and no macro blocks. Effective utilization is 50.2%. OpenROAD assigned 113 signal pins on metal3 horizontally and metal2 vertically with no pin ordering constraints. The DEF contained 113 placed pins. ODB readback confirmed the row, instance and pin counts and placement status.

## Placement and clock tree

The [physical stages](../../hardware/r1_tile/physical.tcl) use OpenROAD dcf36133a369abc8f3c5e5738cd4d82e4903c0e0, the typical 1.10 V, 25 °C corner and the Nangate45 layer RC file. Signal and clock placement estimates use metal3 and metal5 respectively. The assumed clock period is 5 ns (200 MHz), with 100 ps setup and 30 ps hold uncertainty. All synchronous inputs including reset have 0.20/0.75 ns min/max arrival, outputs have −0.10/0.75 ns min/max delay, inputs have 50 ps transition and outputs have 5 fF load. No false or multicycle paths were declared. These generic block constraints do not model package, pads, scan, external timing, CDC or a real host. No DFT insertion, test mode, scan shift/capture constraints or manufacturing tests were performed.

The power grid uses follow-pin metal1 rails and metal4/metal7 stripes. Global placement targeted 0.65 density with timing and routability optimization, followed by design repair, detailed placement and legality checks. The initial clock fanout warning covered 1,869 terminals. The clock tree used 318 CLKBUF_X3 buffers for 1,868 sinks with 211 additional dummy loads. Hold repair added 73 buffers after CTS. Placement RC uses an ideal clock before CTS and propagated clocks thereafter.

| Checkpoint | Instances | Cell area µm² | Worst setup ns | Worst hold ns | Hold TNS ns |
|---|---:|---:|---:|---:|---:|
| Legal placement | 20,065 | 29,346 | +1.4409 | −0.0314 | −0.95 |
| CTS and repair | 20,667 | 29,985 | +1.4347 | +0.0012 | 0 |
| Global route after extra repair | 20,742 | 30,045 | +1.3087 | +0.0239 | 0 |

The first global route exposed −0.0034 ns hold slack (−0.04 ns TNS). Detailed routing rejected the ordinary POWER net one_. Both one_ and zero_ had zero instance and boundary terminals. The replay removes these empty placeholders with a connectivity guard, adds 75 hold buffers targeting 30 ps margin and legalizes again. At 20% routing capacity reduction, signals on metal2–10 and clock on metal4–10, the second global route reported 20,682 nets, 489,379 µm estimated wire and zero overflow. Setup TNS was zero and the final slew, capacitance and fanout violation reports were empty for the three checkpoints. These reports only check limits defined by the library and constraints.

## Vectorless estimate with global-route RC

OpenSTA reported **53.0567 mW** at the assumed 200 MHz, comprising 25.4708 mW internal, 26.9364 mW switching and 0.6495 mW leakage. The clock group contributes 1.7619 mW within the total. Input activity was 0.1 transitions per cycle at duty 0.5, with reset held inactive for power analysis. Timing still includes reset. Neither VCD nor SAIF was supplied. The independent input probabilities do not enforce protocol, operand ranges or a workload distribution. This result cannot establish energy per useful operation, measured chip power or savings for any individual format.

The global-route power-grid check found all VDD and VSS shapes connected. In the global RC annotation report, 2,004 drivers had no parasitics. An ODB check found 211 disconnected outputs and 1,793 nets with only the driving pin and no port. Zero drivers were partially annotated. Grid connectivity does not establish IR drop or electromigration margins.

## Baseline detailed routing and extracted results

The original runtime tile completed detailed routing with nine maximum-capacitance violations. The [incremental ECO](#incremental-capacitance-eco) cleared all nine. The [router log](../../hardware/r1_tile/reports/route.log.txt) records 18,077 violations after the first pass, then 13,149, 12,203, 2,181, 936, 417, 162, 95, 59, 2 and 0. Final wire length was 349,699 µm with 176,165 vias. The router DRC report was empty. The saved database passed the placement check and returned `design_is_routed=1`. Antenna checks reported zero net and pin violations. Both supply grids passed connectivity checks.

[OpenRCX and power report](../../hardware/r1_tile/reports/extract.log.txt) covers 22,536 nets at model index 0. Couplings below 0.1 fF were grounded. After reading back the SPEF, the same 2,004 unannotated drivers had no loads and no drivers were partially annotated. Under the 5 ns constraints above, [worst setup and hold slack](../../hardware/r1_tile/reports/extract.timing.txt) were **+1.3900 ns and +0.0430 ns**, respectively. Both total negative slacks were zero. The worst hold path starts at rsp_ready and depends on the assumed external input delay.

The [electrical report](../../hardware/r1_tile/reports/extract.limits.txt) lists all nine failures. The worst was `_30240_/ZN` at 27.82 fF against 25.33 fF allowed, an excess of 2.49 fF. No slew or fanout violations were reported. The original route, DEF, SPEF and global checkpoint were preserved and rechecked by SHA-256 after the ECO.

| RC used at 200 MHz | Internal mW | Switching mW | Leakage mW | Total mW |
|---|---:|---:|---:|---:|
| Global-route estimate | 25.4708 | 26.9364 | 0.6495 | 53.0567 |
| Detailed-route SPEF | 25.4669 | 26.0699 | 0.6495 | 52.1864 |

Both rows use the same synthetic activity assumptions. The extracted clock group accounts for 1.6817 mW of the total. The figures apply only to this runtime tile. No multi-corner analysis, workload trace, signoff DRC, LVS, IR drop analysis or silicon measurement was performed. The routing and extraction checkpoints remain in scratch as route.odb, route.def and route.spef. Archived text reports omit trailing whitespace.

## Incremental capacitance ECO

The [ECO replay](../../hardware/r1_tile/reports/eco/eco.log.txt) resized exactly six NOR2, two AOI21 and one AOI211 drivers from X1 to X2, preserving their logic functions. Legalization affected 15 instances including the nine replacements. The flow removed wires from 49 incident nets before incremental global routing, which rerouted four guides. A second run produced a byte-identical pre-route database. The [final DEF comparison](../../hardware/r1_tile/reports/eco/comparison.txt) found 316 changed net records but no change in pin endpoints across 22,536 ordinary nets. This structural check does not constitute formal equivalence.

| Typical corner, propagated clock | Baseline | ECO |
|---|---:|---:|
| Cell area, rounded µm² | 30,045 | 30,051 |
| Wire length, µm | 349,699 | 349,711 |
| Vias | 176,165 | 176,203 |
| Maximum-capacitance violations | 9 | 0 |
| Worst setup slack, ns | +1.3900 | +1.3899 |
| Worst hold slack, ns | +0.0430 | +0.0429 |
| Extracted vectorless power, mW | 52.18635 | 52.18972 |

The [ECO router](../../hardware/r1_tile/reports/eco/route.log.txt) reported 706, 229, 220, 65, 5 and finally 0 violations. The saved design passed placement checks and returned `design_is_routed=1`. Both router and antenna reports were empty. The [extraction log](../../hardware/r1_tile/reports/eco/extract.log.txt) confirms zero antenna net and pin violations and connected VDD and VSS grids. The same 2,004 unloaded drivers were unannotated with zero partially annotated drivers.

The SPEF-based slew, capacitance and fanout violation report was empty. The [nine repaired outputs](../../hardware/r1_tile/reports/eco/caps.txt) have at least 15.0463 fF of margin each. The smallest reported margin elsewhere was only 0.22862 fF at `_39380_/ZN`. [Setup and hold](../../hardware/r1_tile/reports/eco/extract.timing.txt) both had zero total negative slack. These margins depend on the original single-corner assumptions. Estimated internal, switching and leakage power were 25.46841, 26.07164 and 0.64968 mW. The 0.00337 mW total change is too small to support a workload-power conclusion.

The independent scratch directory is `/dev/shm/r1-tile-eco`. It contains the new route.odb, route.def, route.spef and full reports. The original checkpoints remain in `/dev/shm/r1-tile`.

## Reproduction

Run at the repo root so the fused ROM paths resolve. Use Verilator 5.054 with its matching include tree, a C++ compiler, NumPy, pytest, Yosys 0.69 with ABC, and OpenROAD as identified above. The pytest simulation cases skip when Verilator is absent. A noexec scratch mount cannot host a Verilator executable. The physical flow runs entirely locally and checks the platform file hashes before use. This run used the pre-existing Liberty and public [Nangate45 platform](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/master/flow/platforms/nangate45) data. For a fresh directory copy the two LEFs from lef/ plus setRC.tcl and rcx_patterns.rules from the platform root.

```bash
export PATH=/tmp/eml-vlt/usr/bin:$PATH
export VERILATOR_ROOT=/tmp/eml-vlt/usr/share/verilator
.venv/bin/python -m pytest -qs tests/test_r1_tile.py tests/test_r1_local.py

# Put yosys and openroad on PATH first.
export TILE_DIR=/dev/shm/r1-tile TILE_LIB=/tmp/r1-next/cells.lib
mkdir -p "$TILE_DIR"
# With the four platform inputs in TILE_DIR
hardware/r1_tile/run_physical.sh map floorplan place cts global
hardware/r1_tile/run_physical.sh power
hardware/r1_tile/run_physical.sh route extract
```

[Runner](../../hardware/r1_tile/run_physical.sh) stages overwrite their own scratch outputs. Use a fresh directory for an independent replay. The initial checkpoint is runtime.odb. Later stages load their predecessor and write stage logs, DEF and ODB for physical changes. The power stage uses global-route RC. The extract stage requires a completed detailed route. Inspect the reports for violations even on a successful process exit.

### Replay the capacitance ECO

With TILE_DIR still pointing at the completed baseline, use a new directory for the [ECO](../../hardware/r1_tile/eco.tcl). The pin list and master types are specific to this mapped checkpoint. The script checks both before rerouting and rejects an existing destination database.

```bash
eco_dir=$(mktemp -d /dev/shm/r1-tile-eco.XXXXXX)
mkdir "$eco_dir/baseline"
cp "$TILE_DIR"/{route.odb,extract.limits} "$eco_dir/baseline/"
cp "$TILE_DIR"/{NangateOpenCellLibrary.tech.lef,NangateOpenCellLibrary.macro.mod.lef,setRC.tcl,rcx_patterns.rules} "$eco_dir/"
TILE_DIR="$eco_dir" hardware/r1_tile/run_physical.sh eco route extract
```

### Reproduce the fixed-mode comparison

The [sequential runner](../../hardware/r1_tile/compare.sh) reads the original map directory and platform files. Each fixed mode gets its own copy of the mapped Verilog, mapping log and physical data in a new scratch tree. The script uses two threads for each floorplan and four for later stages. It completes the global routing attempts before estimating power. The [report collector](../../hardware/r1_tile/compare_report.py) checks the mapped FORMAT and PE_PIPE settings and requires completed stages.

```bash
# Use the original TILE_DIR after mapping, with TILE_LIB and tool paths as above.
comparison=$(mktemp -d /dev/shm/r1-fixed.XXXXXX)
hardware/r1_tile/compare.sh "$TILE_DIR" "$comparison/run"
python3 hardware/r1_tile/compare_report.py "$comparison/run" > "$comparison/results.json"

# Rebuild the four fixed RTL binaries in an executable temporary directory.
.venv/bin/python -m pytest -q tests/test_r1_tile.py -k 'True and not None' --basetemp="$comparison/rtl"
python3 hardware/r1_tile/check_work.py "$comparison"/rtl/test_tile_True_[0-3]_0/Vr1_tile
```

The [no-stall checker](../../hardware/r1_tile/check_work.py) expects fixed pipelined binaries in FORMAT order 0–3. If pytest uses different directory names, pass the four paths explicitly.

### Replay the gate-level traces

Use the existing global-route directory or the completed comparison above. The [runner](../../hardware/r1_tile/activity.sh) reads the original ODBs, [exports gate netlists and pin names](../../hardware/r1_tile/export_activity.tcl), then runs four simulations and four activity analyses in a new directory. It needs Icarus Verilog 13.0, Yosys 0.69, the same OpenROAD build, and the repo test dependencies. Run from the repository root.

```bash
export TILE_LIB=/tmp/r1-next/cells.lib
export PYTHON="$PWD/.venv/bin/python"
scratch=$(mktemp -d /dev/shm/r1-vcd.XXXXXX)
hardware/r1_tile/activity.sh /dev/shm/r1-comparison-01 "$scratch/run"
cat "$scratch/run/activity.json"
```

### Replay all four fixed modes

The optional `four` argument adds BF16 and forward LSE. Keep the two runs in separate fresh directories. The [repeat checker](../../hardware/r1_tile/activity_repeat.py) verifies the input and result files, cell models, gate netlists, pin lists, OpenSTA coverage, power logs and VCDs. Only the VCD creation date is skipped. Run with Python 3.11 or newer and the environment from the preceding example.

```bash
scratch=$(mktemp -d /dev/shm/r1-four.XXXXXX)
for run in first second; do
    hardware/r1_tile/activity.sh /dev/shm/r1-comparison-01 "$scratch/$run" four
done
python3 hardware/r1_tile/activity_repeat.py "$scratch/first" "$scratch/second"
```
