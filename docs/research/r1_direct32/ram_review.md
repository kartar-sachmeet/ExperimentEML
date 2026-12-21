# Direct32 scratch RAM review · 2026_12_19-101811

**REQP-1773 remains open.** The RTL writes whole words correctly in the port test.
The saved connectivity is consistent with duplicated enable logic, but lacks the
driver functions and effective bank selects needed to establish routed safety.
Keep all 130 warnings under review. No waiver, pin change or constraint change.

## What the route shows

Paths below are relative to `~/.local/share/r1-direct32/20261219-timing`.
Vivado 2025.2 reports the same 130 full cell names in
`cloud/results/evidence/drc.rpt` and `signoff/evidence/reports/drc.rpt`.
The message says WEA[3:1] should not be connected to active signal for
WRITE_WIDTH_A ≤ 9. Bundled `hardware/r1_cloud/audit.tcl` lines 42–50
record WEA in **0, 1, 2, 3** order in `cloud/results/evidence/wea.txt`.
The [inventory test](../../../tests/test_r1_ram_mapping.py) joins all rows
by name, independently of report order.

| Scope | Observed |
|---|---|
| 656 sampled RAMB36E2 | 640 width-one scratch cells and 16 width-36 cells |
| Scratch path | `WRAPPER/CL/CL_DRAM_HBM_DMA_AXI_MSTR/core/atg/core/core/engine/ram_reg_<g>_<j>` |
| Each g from 0 through 9 | 51 cells with A,A,A,A and 13 with A,A,B,B where A and B are different net names |
| All and only flagged j | 1, 6, 11, 16, 21, 26, 31, 36, 41, 46, 51, 56, 61 |
| 2,560 sampled scratch WEA pins | 260 distinct net names. Sorting numerically by j then pin, each group begins with six pins on one net followed by 25 runs of ten pins each on distinct nets |

Every split cell shares A with all four pins of its preceding sibling and B
with all four pins of its following sibling. For `ram_reg_0_1` these are
`ram_reg_0_0_i_3_n_0` and `ram_reg_0_1_i_1_n_0`. The ten-pin runs explain
where the splits fall because ten spans two and a half four-pin cells.
These are counts within the export, not total electrical fanout. Neither
replication nor equality follows from that regularity. Even if only WEA[0]
matters, a wrong decode on A could corrupt a word. The other 510 cells
also need checking. `SynthCL.log` lines 2104–11 confirm BRAM inference and
cascade adjustments for non-power-of-two depth.

## Source and executable check

`cloud/direct.tgz` SHA-256 is
`f512f946454c1bf3f020184bc34eab7f4e04ecdab67c6eff9a781fe31d6af9c0`.
The test compares bundled smoke, system and executor bytes with the checkout
and `cloud/inputs.sha256`, then restores the default_nettype wire prefix
from bundled `shell_stage.py` line 22 and checks the staged input manifest
in `cloud/results/evidence`. Executor hashes are
`acc715ce97947de9902e65e746b475511e0bae11faf73f1521aa210d298f1f8e` raw and
`a767fe070ed7a20e0cbbd47dd8dc364531734f691d9957962ee8eadcdcc8a5b4` staged.

The synthesis defines include R1_DIRECT32 and R1_PAGED. The [32-port wrapper](../../../hardware/r1_f2/smoke.sv#L67)
passes BANKS=16 to [r1_system](../../../hardware/r1_system/system.sv#L94),
which passes CAP=131072 to [r1_exec](../../../hardware/r1_exec/r1_exec.sv#L41).
Scratch has 32768 + 512 + 131072 + 151936 = 316288 words and 19 address
bits. [write_word](../../../hardware/r1_exec/r1_exec.sv#L233) queues one
address, one 64-bit value and one enable. On the following rising edge the
RAM samples `we && !rst` and reads the old word on a same-address collision.

From the repository root, run offline with the local evidence available.

```bash
export R1_RAM_BUILD="$HOME/.local/share/r1-direct32/20261219-timing"
source "$R1_RAM_BUILD/env"
TMPDIR=/tmp .venv/bin/python -B -m pytest -q -p no:cacheprovider \
  tests/test_r1_direct32.py tests/test_r1_ram_mapping.py
```

Nine tests passed, including both new checks. Icarus 13 ran the extracted
paged declarations, RAM process and write task with a test driver replacing
the FSM. It queued back-to-back writes to every valid address, overwrote
each with its complement, checked every collision and read back every word.
Reset canceled pending writes at both ends of each 32768-word region,
including the partial final region. A separate temporary mutant retained
bit 1 on overwrites in region 1. Readback failed as required at 32768.
This models a dropped lane, without assuming that physical WEA[2] controls
that bit. The test excludes command sequencing, undefined addresses and
primitive behavior. Without R1_RAM_BUILD it tests checkout RTL and skips
the route inventory.

## What would close the finding

1. Match the open checkpoint to `cloud/results/evidence/checkpoint.sha256`
   (`e223fcd6600f6588f4c8cd8dd20c147fe5bd1fba5721d7d37c7de95ef42b1fe9`).
   With a fresh existing report directory in `$out`, source the optional
   local `signoff/ram_probe.tcl`. It records RAM properties, connected pins
   and the WEA/ENARDEN fan-in cells in `$out/ram_probe.txt`. Require the
   final `complete` record and reconcile all 640 cells against the export.
   Only Tcl syntax and mock execution were checked here. No Vivado probe
   output was available in the reviewed evidence.
2. Establish address, data and cascade order from connectivity. For each
   cell derive its effective write predicate from mode, polarity, clock,
   enable, address and WEA logic. Compare LUT truth tables with inputs
   aligned by source, including register reset and enable histories for
   replicas. Resolve any missing cones before drawing conclusions.
3. Prove for every legal wr and arbitrary data that exactly the mapped 64
   bits at wr update to wd when enabled, and no others change. With reset
   or we low, all words must hold. For a confirmed 32K decomposition the
   expected group predicate is `we && !rst && wr[18:15] == group` after
   accounting for physical permutation. Check row bits, the partial group,
   B-port writes, read latency and old-data collisions under the actual modes.
   Confirm unused-pin behavior and legal connections against the applicable
   RAMB36E2 specification or vendor guidance. Equivalent driver functions
   alone do not settle the active-pin rule.
4. If unsupported or unequal, correct the inference or use a supported
   memory macro with explicit enables. Require equivalence, fresh route,
   clean DRC, timing and resource review before accepting a replacement.
