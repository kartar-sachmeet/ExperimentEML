# Direct32 scratch candidate · 2026_12_19-101811

**HOLD all 130 REQP-1773 warnings.** The [inventory](ram_review.md) and
[routed review](routed_ram.md) establish split WEA connections on width-one
RAMB36E2s. Missing LUT equations leave effective enables unresolved. This
isolated experiment changes the requested memory geometry. It makes no
change to the executor, staged sources, route, constraints or waivers.

## Source experiment

[Wrapper](../../../hardware/r1_f2/scratch_candidate/r1_scratch_candidate.sv)
for R1_PAGED Direct32, CAP=131072 and BANKS=16 only. The saved
`cloud/results/evidence/SynthCL.log` already shows xpm_memory_sdpram
instances elsewhere in the design. Use the same Vivado library, requesting
block memory and shallow banks to encourage wide ports. A single deep
macro could reproduce the original narrow strips. No primitive pin wiring.

For legal addresses 0 through 316287, bits 18:10 select one of 309 banks
and bits 9:0 select a row. Banks 0–307 have 1024 rows. Bank 308 has 896.
The logical capacity is exactly 20,242,432 bits. At a possible two 36-bit
blocks per bank this would use 618 RAMB36E2s. Actual packing is unknown.
The 309-way output selection and broadcast inputs could cost substantial
logic, routing and slack. The original route had only 0.048 ns setup and
0.001 ns hold margin.

The existing write_word queue remains upstream. At a common rising edge,
only the selected bank sees both ena and the scalar full-word wea high for
a valid pending write with we high and rst low. All other words hold.
Reset cancels the pending write and leaves reads active. No storage,
output or selector reset. The selected bank reads on every edge with
latency one and read_first requested. Its output and the registered bank
index update together. Holding rd continues to sample the same row, so a
collision returns the previous word, then the new word on the next read.
Unwritten contents and illegal reads have no contract.

## Local checks

From the repository root with the archived build present, run

```bash
export R1_RAM_BUILD="$HOME/.local/share/r1-direct32/20261219-timing"
source "$R1_RAM_BUILD/env"
source .venv/bin/activate
export TMPDIR=/tmp OPENBLAS_NUM_THREADS=1
python -B -m pytest -q -p no:cacheprovider tests/test_r1_ram_mapping.py tests/test_r1_scratch_candidate.py
src=hardware/r1_f2/scratch_candidate
verilator --lint-only --threads 2 --top-module r1_scratch_candidate "$src/model.sv" "$src/r1_scratch_candidate.sv"
```

The [test](../../../tests/test_r1_scratch_candidate.py) reuses the archive
and manifest checks in test_r1_ram_mapping. Without R1_RAM_BUILD it uses
checkout RTL alone. The reference uses the actual RAM process, geometry
and queue task. The candidate shares those queued inputs. The local model
implements only the requested behavioral contract. It cannot confirm
XPM elaboration, primitive collisions, control polarity or physical mapping.
The stimulus checks independent ports, every legal word, complementary
overwrites, back-to-back old-data collisions, reverse readback and reset
cancellation at both ends of every bank. A temporary bank-zero bit-1
inversion must fail at address zero. The FSM is outside this comparison.

Icarus 13 passed the full matched sweep (about 200 seconds) and the
corrected fault check in separate runs. The initial combined run completed
the match, then failed to elaborate a mutant referencing the generate index.
The tested mutant now selects bank zero by write address. Both existing RAM
checks and Verilator 5.046 lint passed. Staged sources compiled with Icarus
and Tcl control flow ran with mock commands. Vivado was unavailable.

## Later offline probe

Use a fresh private scratch directory with enough space on a disconnected
licensed Vivado 2025.2 workstation. Run the export from the repository
root in the environment above. Only the staged copies are needed there.
Keep the behavioral model out of Vivado. The baseline extracts the original
array and process with equivalent fixed-size ports.

```bash
set -eu
work=$(mktemp -d /tmp/r1-scratch.XXXXXXXX)
python -B -c 'import sys; from pathlib import Path; from tests.test_r1_scratch_candidate import stage; stage(Path(sys.argv[1]))' "$work/probe"
cd "$work/probe"
sha256sum */*.sv */*.tcl > inputs.sha256
for variant in baseline candidate; do
  (cd "$variant" && vivado -mode batch -source probe.tcl -tclargs "$variant")
done
cd candidate
xvlog -sv -d R1_PAGED r1_scratch_candidate.sv tb.sv
xelab -mt 2 -L xpm tb -s scratch_sim
xsim scratch_sim -runall
```

Require PASS 316288 with the installed XPM model and review all assertions
and collision diagnostics. Verify the partial depth, disabled initialization,
read_first behavior and latency against the installed library. Reject
unsupported configurations. Repeat with the synthesized functional netlist
and vendor primitive libraries, allowing configuration startup before
stimulus.

[probe.tcl](../../../hardware/r1_f2/scratch_candidate/probe.tcl) runs
out-of-context synthesis on xcvu47p-fsvh2892-2-e at the saved 10 ns core
period with two threads. Inspect both reports directories, including
drc.rpt, target_drc.rpt, ram.txt through its complete record, utilization,
timing, checkpoint and functional netlist. Verify rule execution and
coverage, all banks, widths, WEA/WEBWE, enables, clocks, modes, decoder
truth tables, row and lane mapping, read mux and unused-pin legality.
Reject unresolved cells, missing evidence, unexpected mapping, warnings
or mismatches. The probe flags narrow candidate writes and target hits.
An isolated baseline may never reproduce post-route replication. A zero
count at synthesis cannot close the finding.

Before adoption, substitute only the array and process in a separate
hash-matched executor copy, retaining the queue and connecting mem as a
wire. Prove all legal write, hold, collision and reset cases on the mapped
design. Repeat system and ATG replays including fault controls, then full
implementation with unchanged constraints. Require clean routed DRC,
reconciled pin functions, timing including setup, hold, pulse and skew,
resource and congestion review, CDC and reset closure, and hardware
readback and workload validation before release. Existing signoff holds
remain independent.

## Vendor checks on 20 December 2026

Vivado 2025.2 XSim passed the 316,288-address test with the installed XPM
library. The initial elaboration failed with XSIM 43-4099. Giving the
candidate the same 1 ns / 1 ps timescale as the bench fixed it. The first
candidate synthesis stopped loading the Questa Tcl app. A fresh standalone
run completed. The original integrated checkpoint is unchanged.

| Isolated synthesis | Block RAM tiles | Narrow instances | CLB LUTs | Registers | REQP-1773 |
|---|---:|---:|---:|---:|---:|
| Baseline | 552 | 88 | 2,300 | 22 | 0 |
| XPM candidate | 618 | 0 | 6,014 | 161 | 0 |

All 618 candidate RAMB36E2 instances report 36-bit A and B writes and
READ_FIRST / WRITE_FIRST modes. The baseline also recorded zero target
hits in isolation, so the experiment only demonstrates that the candidate
avoids the narrow mapping. Both out-of-context reports show infinite setup
and hold slack. Neither measures the integrated read mux or proves timing.
The 130 routed warnings remain open.

Local evidence under `20261220-payload` includes the original attempt
(`ram.tgz`), corrected model test (`sim2.log`) and candidate synthesis
(`synth2.tgz`). The candidate RTL SHA-256 is
`a70a43940aab6eeac432033fd8809102e2a0bcfa84bea5da2579f2c8cdbbcd07`.
The functional netlist SHA-256 is
`e2f153ebcec574a3a11180556e8448ea0cf3d33e417f56753a14a341f08114d0`.
