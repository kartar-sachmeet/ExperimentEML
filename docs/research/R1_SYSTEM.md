# Autonomous DeepSeek R1 Distill arithmetic simulation

The [system top](../../hardware/r1_system/system.sv) connects the controller, execution unit, fixed-point stream, 32-lane projection bank, external KV writer and history reader. A single start pulse supplies a prompt length and decision count. RTL controls all 22 operations, scratch addresses, layer and attention loops, arithmetic, cache requests, signed argmax and feedback. The testbench supplies ROM data, two read-only simulated AXI weight channels, an AXI KV memory and an output sink. It monitors results for comparison. It never schedules model operations.

## What ran

* Pretrained DeepSeek-R1-Distill-Qwen-1.5B, all 28 layers and the full 151,936-way vocabulary projection. The input was the single beginning-of-sequence token 151646. The first decision was 692. That token fed the next step, which emitted 151649. This small case intentionally tests control and arithmetic. It says little about language behavior.
* All 56 layer outputs and both full logits vectors matched a separate CPU integer run bit for bit. A second configuration with the earlier eight-position scratch cache completed in 174,137,105 clocks. The [paged system evidence](r1_system.json) includes the per-layer cycle trace. Counter values describe the simulated protocol and memory model only.
* The [external memory tests](R1_EXTERNAL.md) wrote 131,072 successive positions on one layer, checked address coverage across 28 layers and injected stalls and faults. The external address space is 14 GiB for KV alone. AXI weight channels are separate. The model does not allocate 14 GiB of on-chip RAM.
* In the paged build each prompt token goes through the layers sequentially. The current KV row is written and fetched once. Older positions come from 32-byte reads on the same KV port. On-chip storage holds one position of activations, one KV row, per-position attention scores and logits. The 316,288-word scratch uses 2,471 KiB. The separate short build stores the prefix locally.
* The [attention probe](../../hardware/r1_system/probe.cpp) seeds a single layer-27, head-11 command directly, with synthetic keys, values and queries. At 16, 128 and 512 positions all 128 output channels matched the CPU integer reference. It also checks a read near the 131,072-position limit by jumping to that address and rejects an injected AXI error. The address test skips the intervening computation. No 131,072-token inference was attempted.

The paged replay finished in 173,857,540 clocks. It read 169,027,168 weight beats, wrote 7,168 KV beats and read 39,424 KV beats. Each beat was 32 bytes. With just one historical row, the value reread hits the same beat. The short test needs 64 key and 32 value reads per head beyond the 7,168 current-row reads.

## Mapped resources

The [complete paged RTL top](r1_system_area.json) mapped to 50,680 LUT2–6 cells, 15,816 flip-flops, 646 RAMB36E2 blocks, 10 URAM288 blocks and **zero DSPs** in Yosys 0.69 XCUP synthesis. The pre-mapping checks excluded multiplication, MAC, division, modulo and power cells. All connectivity checks reported zero problems. The mapper issued 4,484 cell port resizing warnings. The numerical replay used RTL before technology mapping. Post-map memory behavior and device fit still need verification.

## Bottleneck

The history reader caches one beat. The attention unit visits each dot twice to determine fixed-point scale and then accumulate terms. For two or more historical positions, each needs 64 single-beat reads for its key and 256 for its value per query head. Across 12 heads and 28 layers that is 3,440,640 bytes per previous position per decoded token beyond the single current row. A 131,071-position history would require about 451 GB of reads for one new token under this access pattern. This is an arithmetic projection. The single outstanding read design is a correctness baseline.

The [parallel follow-up](R1_PARALLEL.md) shares reads across six query heads, consumes four value channels together and compares 32, 64 and 128 projection lanes against this baseline.

## Reproduce

Use the checkpoint and striped images described in [R1 HBM](R1_HBM.md) and a fresh work directory with space for a sparse constant file. The provided fixture stores five prompt IDs and eight rotary positions. It runs one input ID and two decisions. Longer jobs require corresponding IDs and rotary constants. Keep execution in the repository root so the simulation loads the arithmetic ROMs.

```bash
hardware/r1_system/run.sh /tmp/eml-r1 /tmp/r1-image /tmp/r1-system
R1_PAGED=1 YOSYS=yosys hardware/r1_system/build.sh /tmp/r1-system map
```

Run the [execution tests](R1_EXEC.md) and [external cache suite](R1_EXTERNAL.md) separately to isolate protocol or arithmetic failures. The physical board shell, memory controller, routing, clock, power and sustained token rate remain unverified.
