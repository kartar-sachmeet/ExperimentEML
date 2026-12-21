# Qwen HBM tile timing and power

**Structural checks only.** Vivado, xbutil and xrt-smi were unavailable on the local PATH. PCI vendor IDs showed no Xilinx device (10ee), and no XRT device nodes were visible. USB enumeration via lsusb failed to initialize. No board was available for testing. See the [native synthesis results](QWEN_TILE.md) for cell counts. Routed slack, physical power, frequency and energy remain unverified.

## Structural results

Native Yosys 0.69 (9f75ca1f) reported zero problems before and after generic techmap for both banks. SHA-256 prefixes were `9635f7498067` for hbm_bank.sv and `758ab7af214f` for tile_bank.sv.

| Bank | Word depth | Generic gate depth | Representative gate path |
| --- | ---: | ---: | --- |
| Default | 20 | 84 | `core.rows[0].lane.s2_rem[1]` to `s3_m[27]` through mantissa interpolation |
| Tile | 20 | 84 | `core.lanes[0].r2[1]` to `m[27]` through mantissa interpolation |

The word path runs from `long_row` to the state register. These counts measure logic depth only.

## Reproduce locally

From the repository root with native Yosys supporting read_slang and Tcl 8.6 on PATH, run

```bash
export YOSYS=$(command -v yosys)
QWEN_TILE=0 hardware/qwen_hbm/timing/paths.sh gates
QWEN_TILE=1 hardware/qwen_hbm/timing/paths.sh gates
tclsh hardware/qwen_hbm/timing/check_flow.tcl
```

Use native Yosys with read_slang or leave YOSYS unset for the YoWASP fallback. The tile check requires live tile source attributes after optimization and rejects multiply, MAC and DSP48 cells at that stage. Memories stay abstract. Generic gate depth excludes placement, routing, clock skew, target carry chains and memory delays.

[Offline tests](../../hardware/qwen_hbm/timing/check_flow.tcl) exercise the batch Tcl with command doubles, archived English Vivado 2025.2 report text and temporary test fixtures. They cover variant selection, matched implementation commands, activity handling and failure cases. No test fixture supplies a bank result. Actual Vivado command behavior and SAIF report formatting still need validation.

## Matched implementation

On a host with Vivado and VU47P support, run from the repository root

```bash
hardware/qwen_hbm/timing/matched.sh
```

[The launcher](../../hardware/qwen_hbm/timing/matched.sh) runs two batch processes in order, default then tile. Each pair gets a fresh timing/matched.* directory with logs, journals, input hashes and separate routed/ and routed_tile/ outputs. It checks the hashes after each run and returns failure if either bank fails. For a standalone tile run use `QWEN_TILE=1 vivado -mode batch -source hardware/qwen_hbm/timing/signoff.tcl` from the repository root.

Both use hbm_bank with the same streamer, qf_pe, bank and hbm_bank RTL. The tile adds only QWEN_TILE and tile_bank.sv and requires exp36.hex. No MAC, hybrid or CSA option belongs in this pair. [Signoff](../../hardware/qwen_hbm/timing/signoff.tcl) uses xcvu47p-fsvh2892-2L-e, SLR0, identical implementation directives and zero DSP budget. Require complete routing, timing coverage, passing setup, hold and pulse width, and zero routed DSP48 cells. Inspect timing.rpt, internal_max.rpt, internal_min.rpt, fanout.rpt, utilization.rpt and uram.rpt alongside the checkpoint. Confirm tile ROM packing and memory output registers.

[The OOC constraints](../../hardware/qwen_hbm/timing/bank.xdc) target 4.000 ns with 0.150 ns uncertainty. Synchronous I/O delays of 0.000 to 0.500 ns are provisional. Repeat with actual interfaces, clocks, HBM and shell placement before claiming system timing.

## Switching activity

Without SAIF, power.rpt is a vectorless estimate. For workload estimates capture separate traces for each implementation, preferably post-route, with a common DUT scope. The [tile runner](../../hardware/qwen_hbm/tile.sh) produces RTL SAIF traces with a TOP/hbm_bank scope. The example uses /tmp/qwen-tile as its output directory. Confirm scope matching in Vivado.

```bash
QWEN_DEFAULT_SAIF=/tmp/qwen-tile/trace0/bank.saif QWEN_TILE_SAIF=/tmp/qwen-tile/trace1/bank.saif \
QWEN_STRIP_PATH=TOP/hbm_bank hardware/qwen_hbm/timing/matched.sh
```

A standalone run takes QWEN_SAIF and QWEN_STRIP_PATH together. Match input data, completed work, clock, stalls, reset and idle policy. Keep decode and four-context workloads separate. Record each trace duration and completed outputs. Compare dynamic and device static power separately under identical process and thermal settings. For unequal cycle counts use dynamic watts times active-window seconds per completed output, with the same window used for activity capture.

[Report checks](../../hardware/qwen_hbm/timing/checks.tcl) require routed power at the target period, total, dynamic and static watts, overall confidence, and clock, I/O and internal activity confidence. Missing or zero SAIF matches fail. A positive match count can still reflect only ports. Review design nets matched, annotation warnings and internal coverage for both banks, especially ROMs, accumulators and clock enables. Treat vectorless, low-coverage or mismatched workloads as exploratory. Even high-confidence OOC estimates cannot establish board power or HBM transfer energy.
