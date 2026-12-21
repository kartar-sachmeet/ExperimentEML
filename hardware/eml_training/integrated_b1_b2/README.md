# Integrated B1+B2 trainer validation

Run from the repository root with the project virtual environment (PyTorch,
pytest and YoWASP Yosys) and a C++17 compiler.

```bash
.venv/bin/python -m pytest -q tests/test_integrated_b1_b2_board.py
```

The test regenerates the oracle vectors, builds CXXRTL from RTL and checks
the full trace in a temporary directory. To retain the files locally, run

```bash
set -e
d=hardware/eml_training/integrated_b1_b2
out=$(mktemp -d)
echo "$out"
.venv/bin/python "$d/verify.py" --out "$out"
bash "$d/build.sh" sim "$out"
bash "$d/build.sh" bench "$out"
(cd "$out" && B2_TRACE=trace.bin ./bench)
.venv/bin/python "$d/board.py" check "$out/trace.bin"
.venv/bin/python "$d/board.py" prepare "$out"
```

Use the rebuilt executable. Omitting B2_TRACE disables capture. The checker
regenerates the bit oracle and reports the first mismatched step and byte
address. It rejects short or oversized files. A passing trace establishes
memory contents only. AXI and cycle checks run inside the simulation.

## Reusing the forward tape

The current descriptor list uses mode 3 (RESUME) immediately after F1.
It reads the three seed beats and emits the usual 19 backward beats.
The preceding forward pass leaves the final activations, 32-gate tape,
program, parameters and cleared gradients in place. The streamer rejects
RESUME at index zero, after a non-forward descriptor or with invalid
lengths. The host must program all entries before launch and choose the
seed corresponding to the previous tile. Older bitstreams require the
original mode 1 image reload from `ref_trainer.layout(resident=False)`.

The fixed layout permits two overlaps. Targets are disjoint from F1's Y
writes, and B0's fence already waits for B1's S1 writes before A1 can
read them. F1, B0 and A0 retain their fences. The input buffer also
prefetches the next beat while consuming words 6 and 7 of the current
beat. This assumes the existing two-cycle URAM read latency.

CXXRTL results for 16 steps, 80-cycle modeled reads and seeded AXI stalls

| Configuration | Read beats/step | Write beats/step | HBM wait cycles | Total cycles |
| --- | ---: | ---: | ---: | ---: |
| 3867f37 | 134 | 76 | 19,850 | 195,242 |
| New RTL, original descriptors | 134 | 76 | 20,234 | 191,530 |
| New RTL, resident backward | 110 | 76 | 13,680 | 166,032 |

The board test runs both schedules on the rebuilt RTL and compares every
byte of all 16 HBM snapshots. The optimized schedule saves 768 bytes per
step and one 992-cycle forward sweep. Stall counts depend on handshake
timing. The same random seeds can produce different stall sequences when
the number or timing of bus requests changes. The measured 14.96% cycle
reduction assumes the same clock when translating to elapsed time.
The arithmetic pipeline and URAM latency are unchanged. New control and
address paths still require routed timing verification. Native Yosys 0.69
XCUP mapping with the build.sh options used 13,054 LUT1–6 cells, up 36
from 3867f37, with unchanged 4,006 flip-flops, nine URAM288 and zero
DSP48E2. The tracked bench executable and xcup.json are historical
artifacts. Rebuild from source for mode 3.

## Local hardware preflight

```bash
.venv/bin/python hardware/eml_training/integrated_b1_b2/board.py probe
```

This read-only Linux check looks for Xilinx PCI vendor 0x10ee and accessible
xocl render or XDMA user and channel 0 device nodes associated with that
function. Exit 0 indicates candidate host access, 2 means none found and
1 indicates a probe error. Other drivers and layouts may require manual
inspection. The probe cannot establish HBM availability, the loaded design,
timing closure or working DMA. This directory supplies the trainer core.
Actual execution requires a board-specific shell and host controller.

## Capture contract

Load the complete initial.bin once at trainer address zero in a dedicated
1 MiB region. Reset the core once before training. For each step, apply the
configuration in program.json and load the six descriptor rows in order
using desc_idx starting at zero and one desc_we clock per row. Each row holds
read byte address, read beat count, write byte address, write beat count,
mode and fence. Beats are 32 bytes. Set n_tiles to six and pulse start for
one clock. Wait for done, reject err or timeout, and ensure writes are visible
before reading the region. Preserve core and memory state between steps.

Append one full image after each step, in ascending address order, with
little-endian 32-bit words and no headers or padding. The resulting file is
16 MiB. Run board.py check on that file. Keep capture provenance separately
because simulated and physical readback share the same format.

## Timing evidence and bounded adder comparison

The stored [Vivado 2025.2 results](../../../experiments/aws_f2_results/vu47p_v2_and_b1_b2_collated_metrics.json)
for `builds.integrated_b1_b2` on xcvu47p-fsvh2892-2L-e give
`last_route_wns_ns = -4.698`, `last_route_tns_ns = -9686.706` and
`last_route_whs_ns = 0.014`. The [implementation Tcl](../../eml_fpga/aws_f2_v2/build_vu47p_b1_b2_and_trapfree_vivado.tcl)
selects the original trainer, uses out-of-context implementation in SLR0,
a 4.000 ns clock and 0.150 ns uncertainty. Its slack calculation gives
1000 / (4.000 + 4.698) = **114.97 MHz**. The design missed 250 MHz.
This estimate comes from one routed run. The summary contains no path
endpoints. Confirming the limiting logic requires the corresponding
integrated_b1_b2_timing_summary.rpt or routed checkpoint. The earlier
[CA-4 audit](../debate/r2_neon_audit_b1_gpt.json) concerns a different
ECP5 build. The integrated b1_add already computes sticky in parallel.

From the repository root, use native Yosys with ABC (set YOSYS to its
executable if needed). Each subprocess has a 25-second timeout.

```bash
.venv/bin/python hardware/eml_training/integrated_b1_b2/adder_depth.py
.venv/bin/python -m pytest -q tests/test_integrated_b1_b2_adder_depth.py
```

Yosys 0.69 (9f75ca1f), generic ABC LUT6 mapping, longest path excluding FFs

| Isolated adder | LUT levels | LUTs |
| --- | ---: | ---: |
| Original b1_add with output register (8667a74) | 34 | 569 |
| Updated b1_add with output register | 31 | 629 |
| Alternate b1i_add_comb without pipeline | 35 | 594 |
| Alternate b1i_add2 with intermediate and output registers | 21 | 540 |

The updated adder computes both possible exponents while rounding the
fraction. A reduction AND of the retained bits and guard bit selects the
carry case. This saves three levels without adding a cycle. The alternate
split adds one cycle. ABC mapping can vary with source ordering and tool
build, including counts for unchanged modules.

A separate full-trainer comparison using native Yosys 0.69 and the
build.sh XCUP synthesis options measured 12,960 to 13,018 LUT1–6 cells.
Both builds used 4,006 flip-flops, nine URAM288 and zero DSP48E2.
The checked-in xcup.json predates this change.

The four-step SAT miter compares arbitrary consecutive operands at steps
3 and 4 against a delayed reference. Checking step 2 intentionally fails
with unconstrained initial state. Generic mapping omits dedicated carry
timing, physical routing and surrounding logic. No MHz gain follows from
these counts.

The current cycles.json totals 166,032 cycles over 16 steps. The alternate
[simulation](claude/cxxrtl_report.json) totals 147,838 and 151,684 cycles
under two other memory schedules. Read traffic differs (110 versus 178
beats per step). The stored xcup.json and claude/synth_xcup.json also
show different whole-core LUT counts (13,205 versus 26,703). These runs
cannot isolate the adder's effect on throughput.

## Extracting the next routed result

Retain the full report from the existing post-route
`report_timing_summary -delay_type min_max -max_paths 20` step. From the
repository root, supply its path to the reader. Keep the raw report with
the JSON for inspection of individual nets and cell delays.

```bash
d=hardware/eml_training/integrated_b1_b2
.venv/bin/python "$d/routed_paths.py" integrated_b1_b2_timing_summary.rpt > paths.json
.venv/bin/python -m pytest -q tests/test_integrated_b1_b2_routed_paths.py
```

The reader checks the top name, routed design state and agreement between
the worst setup path and summary WNS. It ranks setup paths by slack and
records endpoints, path group, logic levels, primitive counts, logic and
route delays, hold summary and report SHA-256. Both trainer variants share
a top name. Record the RTL revision, variant and constraints alongside
each report. Check the worst endpoints and delay breakdown before
attributing any frequency change to the adder.
