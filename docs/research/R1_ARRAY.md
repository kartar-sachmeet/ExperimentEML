# R1 parallel row array

[RTL](../../hardware/r1_tile/array.sv) · [Measured results](../../hardware/r1_tile/reports/array/results.json) · [Regression](../../tests/test_r1_array.py) · [Single tile](R1_TILE.md)

The 16 × 16 grid implements 256 independent output rows. One accepted scalar drives all 256 products in a clock. Each row retains 16 weights and accumulates one dot product per input vector. The CUDA analogy is limited to a common operation across independent row indices. The block has no instruction engine, thread scheduler or CUDA software interface.

The [early reload experiment](R1_RELOAD.md) optionally overlaps replacement weights with output readout. The original interface and all prior routed designs use the default serialized schedule.

## Interface and arithmetic

All transfers use valid and ready on rising edges. Assert synchronous active-high `rst` to discard partial work and invalidate the matrix. Data registers need no reset. The first accepted term starts a fresh sum.

1. Load 256 consecutive **accepted** weight beats. For beat `16*g+t`, lane `l` in bits `[l*W +: W]` writes term `t` of row `16*g+l`. All indices start at zero. The 4,096 resident weights occupy 4 KiB for Log8 or INT8 and 8 KiB for BF16.
2. Supply 16 accepted `x` beats per vector. A gap injects zero without advancing the term index. Every row uses the same term index. A new load has priority at a vector boundary and waits for all prior responses to drain. Finish a full reload before sending more vectors.
3. Consume 16 beats per vector in `out_group` order 0–15. Lane `l` in `results[l*32 +: 32]` returns row `16*out_group+l`. A 256-word result bank allows the next accumulation to overlap readout. Backpressure holds the output stable and eventually blocks input when the next sum awaits capture. The last transfer can free the bank for capture on that edge.

`FORMAT` selects one existing [PE](../../hardware/r1_local/pe.sv) at elaboration. The caller supplies bounded, pre-encoded values and handles scales outside the array. Results are signed 32-bit Q14. Log8 (0) uses quantized base-two exponents and a rounded fractional lookup. INT8 (1) multiplies signed Q7 codes. BF16 (2) truncates each bounded product to Q14 before accumulation. Floating-point accumulation and unrestricted IEEE inputs are outside this contract. Forward LSE performs a different reduction and is excluded.

## Cycle measurements

[Fixture generator](../../hardware/r1_tile/array_bench.py) uses NumPy seed 713, two 256 × 16 weight matrices and the same 32 length-16 vectors, including one-hot and mixed-sign patterns. The [encoder](../../hardware/r1_local/accuracy.py) normalizes each row and vector separately before format-specific quantization. The [scoreboard](../../hardware/r1_tile/array_tb.sv) compares every group bit for bit with the [tile reference](../../tests/test_r1_tile.py). Six builds each passed 16,384 row checks across the two matrices. This checks encoded arithmetic. Numerical accuracy relative to unquantized inputs can differ by format.

The first matrix ran continuously. Each format delivered 8,192 outputs from 512 scalar transfers and 512 result transfers. Resident clocks count from the first input through the last output handshake inclusive. Cold clocks include 256 additional load clocks. First valid counts clocks through result capture, including the first input clock.

| Schedule | Clocks between vector starts | First valid | Resident clocks | Cold clocks | Simultaneous input/output transfers | Product terms per resident clock |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 16 | 17 | 529 | 785 | 495 | 247.77 |
| PE_PIPE | 17 | 18 | 561 | 817 | 465 | 233.64 |

Each run contains 131,072 useful products. For N continuous vectors the resident count is N times the start interval plus 17. The registered product adds a drain clock per vector. Frequency gains from pipelining remain untested.

The replacement matrix ran with load gaps, input bubbles and output stalls. Direct took 785 clocks after loading, with 253 held output cycles and 163 blocked input cycles. PE_PIPE took 784, with 252 held and 164 blocked. Stimulus depends on the absolute cycle, so stall phases differ. Both delivered all 512 beats in order. Reset tests interrupted a partial load and a stalled response with the next vector in progress. Icarus reports broadened sensitivity for constant selects in the reused Log8 combinational logic.

## Hierarchical Nangate45 mapping

[Mapping script](../../hardware/r1_tile/array_map.sh) uses a hash-checked typical Liberty file. Yosys retained 256 row instances. Counts include repeated leaf cells, local storage, controller and output mux. The Log8 runs also checked for absent multiply and multiply-accumulate operators before synthesis.

| Format | Schedule | Standard cells | DFFs | Cell area (µm²) |
|---|---|---:|---:|---:|
| Log8 | Direct | 258,496 | 49,171 | 518,752.934 |
| INT8 | Direct | 312,766 | 49,171 | 570,028.690 |
| BF16 | Direct | 459,464 | 81,939 | 890,845.704 |
| Log8 | PE_PIPE | 264,981 | 57,620 | 554,120.826 |
| INT8 | PE_PIPE | 321,042 | 57,620 | 607,918.528 |
| BF16 | PE_PIPE | 467,953 | 90,388 | 928,749.374 |

Storage maps to flops. Direct counts include 8,192 accumulator bits, 8,192 result bits and 19 control bits beyond the weights. PE_PIPE adds 33 bits per row and one control bit. ABC used BUF_X1, a 5 fF load and a 1,000 ps optimization target per module. Area is summed library cell area. Only Log8 direct has physical results below. Single-tile physical results do not establish array frequency or energy.

## Reproduce locally

From the repository root with Icarus 13.0, Verilator 5.054, Yosys 0.69 and the project Python environment, run the following in a subshell. The regression alone uses the archived mapping numbers and reruns RTL when Icarus and vvp are available.

```bash
set -e
export TMPDIR=$(mktemp -d /dev/shm/r1-array-XXXXXX)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
ulimit -v 2800000
taskset -pc 0-2 $$
hardware/r1_tile/array_map.sh /tmp/r1-next/cells.lib "$TMPDIR/map"
.venv/bin/python -B -m hardware.r1_tile.array_bench "$TMPDIR"
cmp "$TMPDIR/results.json" hardware/r1_tile/reports/array/results.json
for fmt in 0 1 2; do
  for flags in "" -DPE_PIPE; do
    verilator --lint-only --Mdir "$TMPDIR/lint" $flags -GFORMAT=$fmt --top-module r1_array hardware/r1_local/pe.sv hardware/r1_tile/array.sv
  done
done
.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_r1_array.py --basetemp="$TMPDIR/final"
```

## 256-row physical run, December 18

The [Log8 direct audit](../../hardware/r1_tile/reports/array/log8-direct-physical.txt) covers the local Nangate45 typical run through global routing and vectorless power on December 18, 2026 at 19:17 IST. The [floorplan](../../hardware/r1_tile/reports/array/log8-direct-floorplan.txt) placed all 660 pins around a 1,036,527.520 µm² core. The array includes weight flops and the output bank. External memory and host logic are excluded.

All components were placed at each checkpoint. CTS built one tree for the 5 ns `core` clock on `clk` with 49,171 sinks and 7,718 clock buffers. Timing uses an ideal clock at placement and propagated clocks thereafter.

| Checkpoint | Worst setup (ns) | Worst hold (ns) | Max capacitance violations |
|---|---:|---:|---:|
| Placement | +1.1751 | +0.0164 | 1 |
| CTS | +1.4361 | −0.0099 | 14 |
| Global route | +1.4024 | +0.0006 | 39 |

Global routing added 129 hold buffers before routing. Estimated hold margin was just 0.6 ps. The worst capacitance exceeded its limit by 46.60 fF at `hold17907/Z`. No slew or fanout violations were listed. Routing demand was 16.65% of capacity with zero overflow on every layer. VDD and VSS passed shape connectivity checks. **291.49 mW** is the global vectorless estimate with input activity 0.1, duty 0.5 and reset low.

### Detailed route retry and extraction

The [t8p retry audit](../../hardware/r1_tile/reports/array/log8-direct-retry.txt) confirms **detailed routing completed with zero final TritonRoute violations**. The original run stopped during design read (DRT-0305) on `group[0].row[0].u/genblk1.pe/zero_`, an ordinary GROUND net. Comparing the global and routed DEFs confirms the retry removed exactly 256 empty hierarchical `/zero_` nets. The two special nets remained. Detailed wire length was 3,667,130 µm with 1,890,558 vias, compared with a global estimate of 5,370,505 µm. The final `drc.rpt` was empty and extraction reported `design_is_routed=1`. Router DRC does not establish antenna or signoff clearance.

**SPEF readback blocked the earlier retry.** OpenRCX reported 312,418 nets finished, but `route.spef` ends mid-record at line 8,846,143, where OpenSTA failed with STA-0164. Only 208,885 of 208,886 net sections close. The cause of truncation is unknown. The flow stopped before annotation, clock skew, timing, electrical limits, vectorless power, antenna and routed grid checks. The global 0.6 ps hold margin, 39 capacitance violations and 291.49 mW estimate therefore have no extracted comparison from that run.

### Persistent rebuild and capacitance repair

The [persistent rebuild evidence](../../hardware/r1_tile/reports/array/log8-direct-eco.txt) supersedes the incomplete extraction for the 256-row direct Log8 block. All 262,753 SPEF sections closed. OpenSTA listed 54,838 unannotated drivers. All resolved to pins with no connected loads and none were partially annotated. Router DRC and antenna counts were zero. Both supply grids passed connectivity checks.

At 5 ns, extracted setup and hold slack were +1.3623 and +0.0575 ns with zero TNS. Cell area was 532,313 µm² and estimated vectorless power was 284.53 mW at the same activity assumptions. **49 maximum capacitance violations remain in this baseline**, with the worst 53.98 fF over limit. This is a single-corner block estimate.

The [array repair](../../hardware/r1_tile/array_eco.tcl) checks both input hashes, driver types and signal nets. It upsizes 35 X1 cells and replaces 14 data-path hold buffers with stronger non-inverting buffers. Legalization affected 169 nets. Recheck hold in particular after the buffer changes. In a fresh platform directory with TILE_DIR, TILE_LIB and TILE_MODE=log8-direct set, link the reviewed checkpoint directory as `$TILE_DIR/baseline` and run `bash hardware/r1_tile/run_physical.sh eco route extract`. Keep the original intact. Recheck timing, electrical limits, routing, annotation, antennas and both grids before comparing matched INT8 and BF16 routes.

### First repair and follow-up

The first repair reached zero router violations and +1.3603 ns extracted setup slack. It still failed hold by 0.0026 ns from `weights[20]` through `hold17907`. One capacitance violation remained on `_10706_/ZN`, which drives `results[116]` at 61.40 fF against a 59.36 fF limit. See the [first repair evidence](../../hardware/r1_tile/reports/array/log8-direct-eco.txt).

For the second pass use the same command in another fresh platform directory with `baseline` pointing at the first repair. The script recognizes the routed checkpoint hash and checks both the timing and limit reports. It reduces `hold17907` from BUF_X8 to BUF_X4 (235.20 fF observed versus a 242.31 fF limit) and upsizes the output NAND2 from X1 to X2. Five nets were affected. The second extraction reported no electrical violations, zero router DRC or antenna violations and connected grids. Area was 532,339 µm² and vectorless power was 284.5334 mW. All 262,753 SPEF sections closed. The 54,838 unannotated drivers had no loads. Setup passed at +1.3615 ns but hold failed at −0.0005 ns on `weights[19]`. The rounded total negative slack of −0.00 ns does not clear this failure.

### Third pass hold trial

With the second pass SPEF, all 11 paths below 10 ps hold slack among the 256 worst distinct endpoints passed through `hold17972`. Replacing this two-load data buffer from CLKBUF_X3 to CLKBUF_X1 moved worst hold from −0.496 to +9.881 ps and retained +1.361511 ns setup. The trial electrical report was empty. These numbers reuse prior wiring. For fresh evidence run the same three repair stages with the second pass as `baseline`. Require nonnegative extracted setup and hold along with clean electrical and routing checks.

**Third pass verified after rerouting.** Fresh extraction at the Nangate45 typical corner gave +1.3613 ns setup and +0.0094 ns hold with zero TNS at 5 ns. Router DRC, electrical and antenna violation counts were zero. Both supply grids passed and all 262,753 SPEF sections closed. The [verification record](../../hardware/r1_tile/reports/array/log8-direct-eco.txt) includes the final ODB and SPEF hashes. Cell area was 532,339 µm² and the vectorless estimate was 284.5334 mW. This covers one block and one process corner. Workload energy and multi-corner signoff remain open.

For matched comparisons repeat the flow below with `TILE_MODE=int8-direct` and `TILE_MODE=bf16-direct` in separate directories. Add `route extract` after `power`. Compare pre-repair runs first. Keep post-repair numbers separate and distinguish vectorless estimates from activity-based energy.

### Matched direct arrays before repairs · 20 December 2026

The [three extracted baselines](../../hardware/r1_tile/reports/array/matched-direct.txt) use the same 5 ns clock, direct scheduling, Nangate45 typical library, 256 rows and vectorless activity model. Each passed router DRC, antenna, setup, hold and supply connectivity checks. Electrical limits failed in all three initial routes.

| Mode | Cell area µm² | Estimated mW | Setup ns | Hold ns | Cap failures | Slew failures |
|---|---:|---:|---:|---:|---:|---:|
| Log8 | 532,313 | 284.5294 | +1.3623 | +0.0575 | 49 | 0 |
| INT8 | 581,080 | 294.8792 | +1.4072 | +0.0593 | 60 | 1 |
| BF16 | 913,130 | 451.2400 | +0.8557 | +0.0559 | 52 | 0 |

On these baselines Log8 had 8.39% less cell area and 3.51% lower estimated power than INT8. Relative to BF16 the differences were 41.70% and 36.94%. BF16 uses a truncated Q14 dot product. Activity from actual inference and memory outside the array are excluded. Keep repaired measurements separate.

The [matched repair](../../hardware/r1_tile/matched_eco.tcl) checks the original checkpoints and limits. INT8 output `_12063_/ZN` failed both slew and capacitance. The 61 reports describe 60 pins. The repair changes those 60 drivers plus three upstream hold stages. BF16 changes 52 drivers and one hold stage. Repeat the original flow with the matching mode in a fresh directory using the reviewed baseline as described above. Rerun extraction and all electrical checks before claiming closure.

The [repaired INT8 array](../../hardware/r1_tile/reports/array/int8-repaired.txt) passed the same single-corner checks as repaired Log8. Setup and hold slack were +1.4062 ns and +0.0248 ns. Cell area was 581,115 µm² and vectorless power was 294.8818 mW. Both repaired baselines use serialized reloads.

### Reproduce through global power

Use a separate empty scratch directory per mode. Populate TILE_DIR with the two Nangate LEFs, setRC.tcl and rcx_patterns.rules checked by [run_physical.sh](../../hardware/r1_tile/run_physical.sh). Place Yosys 0.69 and OpenROAD dcf36133 on PATH. The first run used four physical design threads after floorplanning.

```bash
export TILE_DIR=/path/to/scratch TILE_LIB=/path/to/cells.lib
export TILE_MODE=log8-direct TILE_THREADS=4
hardware/r1_tile/run_physical.sh map floorplan place cts global power
```
