# F2 shell integration for R1

The [subsequent physical F2 run](R1_CLOUD.md) matched both tokens but flagged a denied command. Earlier integration milestones below predate the board test.

## Local boundary

The [adapter](../../hardware/r1_f2/atg.sv) replaces the secondary AXI master of the [pinned AWS CL_MEM_PERF example](https://github.com/aws/aws-fpga/tree/c0671419010779e0ebcc136987ba2c8fd167b063/hdk/cl/examples/cl_mem_perf). The existing AWS DMA, DDR and HBM paths remain in place. The [AWS memory map](https://awsdocs-fpga-f2.readthedocs-hosted.com/latest/hdk/cl/examples/cl-mem-perf/README.html) puts HBM at 0x10_0000_0000 after the 64 GiB DDR window. The addresses in [the staging plan](r1_f2_plan.json) are relative to their own windows.

The [read bridge](../../hardware/r1_f2/bridge.sv) rotates among four weight requesters, KV and the constant reader. It accepts one burst at a time, aligns requests to 64-byte lines, preserves the original ID internally and unpacks each response into the requested 32-byte halves. Each request must be within a single 4 KiB page. The constant reader consumes a full line. A KV write combines two half-lines with their byte enables. The only supported write is a full aligned KV page. The downstream burst width is 512 bits. This serialized bring-up design trades throughput for a minimal ordering model. Neither the [64-byte ceiling experiment](R1_FIXED.md) nor the [independent-port rehearsal](R1_F2.md) predicts its hardware speed.

## Reproduction

Start with a clean disposable checkout of aws/aws-fpga at c0671419010779e0ebcc136987ba2c8fd167b063. Set AWS_FPGA_REPO_DIR to the checkout. From the ExperimentEML root, using a scratch filesystem with room for compiled RTL and the pinned R1 image and fixture, run the following.

```bash
set -euo pipefail
out=$(mktemp -d)
hdk="$AWS_FPGA_REPO_DIR/hdk"
sdk="$AWS_FPGA_REPO_DIR/sdk"
image=/dev/shm/eml-r1-image
fixture=/dev/shm/r1-strong
.venv/bin/python -m hardware.r1_f2.stage "$image" "$fixture" > "$out/plan.json"
hardware/r1_f2/check_hdk.sh "$hdk" "$out/interface"
hardware/r1_f2/check_host.sh "$sdk" "$out/host" "$image" "$fixture"
hardware/r1_f2/atg.sh "$out/bus" "$image" "$fixture"
.venv/bin/python -m hardware.r1_f2.overlay "$hdk"
hardware/r1_f2/check_overlay.sh "$hdk" "$out/control"
```

The [overlay generator](../../hardware/r1_f2/overlay.py) verifies seven upstream hashes, preserves the original example and creates a sibling cl_r1_64 directory. It leaves the top module named cl_mem_perf. Run on the intended build machine because the generated RTL embeds absolute ROM paths. The HDK lint uses the real interface definitions and the adapter with a fixture top. The complete AWS shell, IP and timing constraints require separate HDK simulation and implementation. The stock secondary master tests no longer apply to this register window. All four simulator lists now load the same R1 sources as synthesis. Filenames include the parent directory so the two bank modules remain distinct.

## Local checks on December 17

The [serialized replay](r1_atg_replay.txt) completed in **289,941,078 simulated clocks** with status 0x2f and tokens **692, 151649**. The adapter received 84,513,584 HBM lines, delivering 169,027,168 half-line weight beats. DDR supplied 237,651 constant lines and accepted 3,584 KV writes of 64 bytes each. The two fault runs rejected ROM and weight errors at steps 11 and 142,899. The full replay ran in Verilator against a local bus model.

This took 2.43 times the cycles of the [independent-port replay](R1_F2.md). Port sharing, response timing and backpressure differ, so the ratio does not isolate any one cause. Before growing the compute array, measure time waiting for grants, responses and consumers. Compare multiple outstanding reads on the same memory model while requiring the same tokens, traffic and fault checks.

The bridge passed 8,256 possible nonempty 32-byte-aligned read windows within one page and 1,651 interleaved full-line constant reads under stalls. It detected early and late RLAST. The SDK stand-in passed full readback and rejected a bad signature and corrupted data.

The [control test](../../hardware/r1_f2/test_r1_control.sv) passed against the generated overlay with the [local fixture](../../hardware/r1_f2/control_fixture.sv) and pinned AWS bus definitions. It reads the signature and idle state, then sends an invalid command and checks for rejection. Only the upstream files used by these tests were staged locally. Run test_r1_control through the complete HDK next. Require R1 CONTROL PASS and check the simulation log for errors. The fixture drives the configuration bus directly, bypassing PCIe and the OCL decoder. The pinned example's Makefile.vivado defines DONT_COMPILE_HBM, so this control check cannot certify HBM traffic. A separate HBM-enabled test is required.

## Control and readback

Only use the [slot-zero host](../../hardware/r1_f2/host.c) on an explicitly authorized board with the expected R1 AFI and XDMA driver. Link against the matching FPGA management library. Verify the image identifier externally before invoking the host. The R164 register protects against accidental use of a different design, but it cannot authenticate the image. Verify the input hashes before any DMA write. The host overwrites the three windows and reads all three back before writing the start pulse. Reinitialize the FPGA between jobs. A hardware timeout requires recovery before another launch.

| PF0 BAR0 offset | Meaning |
|---|---|
| 0x500 | Write 1 to launch once. Read bits 0 through 7 for HBM ready, DDR ready, launched, done, core fault, passed, protocol fault and rejected command |
| 0x504, 0x508 | First and second token |
| 0x50c, 0x510 | Cycles low and high |
| 0x514, 0x518 | Weight beats low and high |
| 0x51c | Read-only 0x52313634 signature |

The expected final status is 0x2f. Read counters only after completion. The [offline SDK stand-in](../../hardware/r1_f2/mock_sdk.c) writes the full files to anonymous memory and exercises readback and failure detection. It supplies synthetic register values, including the cycle counter. Only the RTL replay actually computes the tokens.
