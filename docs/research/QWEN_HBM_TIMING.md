# Qwen HBM bank timing

**Structural checks passed. Routed timing is unverified.** The strongest arithmetic candidate is the stage 3 interpolator. The longest word-level control path is the drain decision. Neither depth measures delay. Vivado was unavailable locally. The local Nix store has OpenSTA 2.7.0, but I found no matching routed bank and device timing inputs in the project.

The depths here cover the earlier reload design. The [tagged bank comparison](QWEN_REUSE.md) adds separate routing targets. Set `QWEN_MAC=1` for the 32-DSP design in `routed_mac/` or leave it unset for the zero-DSP target in `routed/`. Both use the same device, SLR and constraints.

## Reproduce the local checks

From the repository root, run the [path script](../../hardware/qwen_hbm/timing/paths.sh) with the existing virtual environment.

```bash
hardware/qwen_hbm/timing/paths.sh small
hardware/qwen_hbm/timing/paths.sh streamer
hardware/qwen_hbm/timing/paths.sh hbm
hardware/qwen_hbm/timing/paths.sh gates
```

YoWASP Yosys 0.71 (`b4c586fd3`) reported zero problems at each check. The tested [hbm_bank.sv](../../hardware/qwen_hbm/hbm_bank.sv) SHA-256 starts with `d48edb9c359d63ba`. It uses two read channels and 32 compact rows.

| Run | Representation | Longest path length | Representative path |
| --- | --- | ---: | --- |
| small, N=1 W=14 | Word cells | 11 | `s2_rem` → `u_interp.part` → `s3_m` |
| small | Generic gates | 84 | `s2_rem[1]` → `s3_m[27]` |
| streamer, standalone defaults | Word cells | 16 | `m_rid[2]` → `rh` → `rgot` write logic |
| hbm | Word cells | 20 | `long_row` → `ports[0].dma.n_tiles` → `flushed` → `state` |
| gates, full hbm_bank | Generic gates | 84 | `core.rows[0].lane.s2_rem[1]` → `u_interp.part` → `s3_m[27]` |

The script runs `read_slang -j 1`, flattens and optimizes, preserves memories with `memory -nomap`, then runs `check -assert -nolatches` and `ltp -noff`. The small and gates runs repeat the path check after generic `techmap; opt`. A wide add counts as one word cell and expands into many generic cells. Word-level bit labels can be representative. Neither model accounts for FPGA carry chains, LUT packing, physical fanout, wire delays or clock skew. The standalone streamer uses TB=11 with write logic available. The bank uses TB=9 and read-only descriptors. No Xilinx synthesis was used for these measurements.

## Carry-save experiment

The optional `QF_CSA` variant in [qf_pe.v](../../hardware/qwen_fixed/qf_pe.v) compresses shifted terms, base and rounding constant before a single final carry-propagating addition. The full bank's longest generic path fell from 84 to 59 gates, now running from the scale register to the output rescaling logic. The longest word-level path remained 20. The new variant matched all 524,288 ROM/residue combinations and all 112 transfer cases plus 14 rejection controls, including cycle counts. The full-model projection replay and area report use the original arithmetic. The carry-save version is experimental until the two implementations can be routed under identical constraints.

```bash
QF_CSA=1 hardware/qwen_hbm/timing/paths.sh gates
hardware/qwen_hbm/timing/check_interp.sh
```

## Run local Vivado implementation

With Vivado and the target part installed, start from the repository root.

```bash
cd hardware/qwen_hbm/timing
vivado -mode batch -source signoff.tcl -log vivado.log -journal vivado.jou
```

[signoff.tcl](../../hardware/qwen_hbm/timing/signoff.tcl) resolves ROM paths from the repository root. It follows the [prior VU47P flow](../../hardware/eml_fpga/aws_f2_v2/build_vu47p_b1_b2_and_trapfree_vivado.tcl) with part `xcvu47p-fsvh2892-2L-e`, SLR0 pblock, out-of-context synthesis, zero DSP budget, placement, physical optimization, routing and hold repair. The [XDC](../../hardware/qwen_hbm/timing/bank.xdc) requests a single 4.000 ns clock on `clk` with 0.150 ns uncertainty. **The 0.000 ns minimum and 0.500 ns maximum I/O delays are provisional assumptions** for synchronous neighbors, including reset. Replace them with actual interface constraints and rerun in the linked design with HBM, clock distribution and shell placement. No paths are waived.

Inspect the current run's `routed/` reports even if the batch exits with an error.

- Check `route.rpt` for complete routing and `timing.rpt` for coverage, WNS/TNS, WHS/THS, failing endpoints and pulse width. Require nonnegative setup, hold and pulse width margins with no failing endpoints.
- Compare `max.rpt` and `min.rpt` with `internal_max.rpt` and `internal_min.rpt` to separate interface and register paths. Use `routed.dcp` for placement inspection.
- Review `fanout.rpt`, `utilization.rpt` and `uram.rpt` for control replication, unexpected fabric memories, DSP use and URAM output registers.

[Report checks](../../hardware/qwen_hbm/timing/checks.tcl) expect English Vivado 2025.2 formatting. Missing fields, incomplete routing, coverage failures or an unsuccessful timing summary raise errors. The flow also checks for finite nonnegative max/min slack and zero DSP48 cells. Local Tcl 8.6 tests used archived timing summaries, edited copies to isolate hold and coverage failures, and synthetic route text. Vivado commands and actual route report formatting remain untested.

## Where to investigate first

1. **Interpolation.** [qf_interp](../../hardware/qwen_fixed/qf_pe.v) chains nine conditional partial sums plus the base add. If routed setup confirms it, try a balanced tree preserving the 41-bit sum, single rounding bias and final truncation. A pipeline cut requires matching delay on metadata and a latency regression. Also inspect the stage 4 and 6 variable shifts and the stage 5 saturating accumulator. A register in the accumulator feedback changes consecutive-term behavior.
2. **Drain and channel control.** Both [streamers](../../hardware/eml_training/b2_claude_hbm_streamer/eml_hbm2_pingpong_streamer.v) feed the DRAIN exit. If the flush predicates dominate, register a joint completion decision in DRAIN, clear it per job and verify the extra cycle against outstanding results and backpressure. Check the RID priority mux separately with realistic input delays. Preserve response alignment and per-ID accounting.
3. **Wide data movement.** Inspect the 512-bit FIFO read and phase-dependent 448-bit select into `packed_col`, the shared activation and issue controls across 32 lanes, and the 32-to-1 result mux to `out_data`. If routing dominates, try local register replication or an elastic output register. Preserve `out_row` and data under stalls. Verify the two-cycle buffer read assumed by `pending1/pending2` and the inferred memory output registers before changing fetch scheduling.
