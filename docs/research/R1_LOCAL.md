# R1 local qualification · 17 December 2026

The candidate keeps 64 lanes, two banks, shared attention, paged history and the original 14-bit weight encoding. The two new RTL options default off. The [previous F2 and RTX 4090 measurements](R1_CLOUD.md) remain the physical reference. The earlier F2 image returned 0xaf, including the command-denied bit. No result below clears that board fault.

## Memory and control

R1_BUFFERED transfers both halves of an aligned 512-bit response into one of four independent 64-line queues. A single unpaired half uses one entry. Each reader can take one 256-bit beat per clock. There is still one external AXI read transaction outstanding at a time. Overlapping internal deliveries does not create four physical HBM channels or lift the 64-byte per clock input bound. At 100 MHz even perfect delivery of 84,513,584 weight lines takes at least 845.136 ms for two decisions, about 16.2 times the 52.277 ms GPU median. Reuse, smaller transfers or wider independent physical accesses would have to change that bound.

Both bridge modes passed 9,907 request cases and early and late RLAST injection. The independent queue scoreboard checked 33,438 output beats and encountered 5,452 full cycles, including reset, wrap and stalls between halves. The disposable HDK overlay and staged synthesis script contained both defines. The local direct configuration fixture accepted one write and three reads. This fixture bypasses the clock crossing. It cannot certify the XPM path or shell timing.

The [candidate AXI replay](r1_local/atg.txt) took 183,779,330 clocks against the [original serialized replay](r1_atg_replay.txt) at 289,941,078 clocks. Both used the same deterministic stalls, 84,513,584 HBM lines, 237,651 constant lines, 3,584 KV stores and decisions 692 and 151649. The candidate checked status 0x2f and independently counted 169,027,168 accepted weight beats. Two ports accepted together on 41,817,551 clocks, with a peak of two. ROM and weight fault injections both stopped execution.

Together the buffered interface and short executor saved 36.61% of clocks (1.58× throughput at equal frequency). This joint run cannot isolate the buffer effect by itself. At a hypothetical 100 MHz the simulated cycle count corresponds to 1.838 s for two decisions, about 35.2× the measured RTX 4090 median. The shell model omits physical memory and crossing delays. The original board needed about 568.5 million clocks where the old AXI replay took 289.9 million. Do not extrapolate a board speedup from either ratio.

Local UltraScale+ mapping of r1_f2_atg with both options enabled used zero DSPs, 20 URAM288, 674 RAMB36E2 and six RAMB18E2. The pre-map operator guard and post-map structural check passed. All 4,614 Yosys warnings reported cell-port resizing, including memory address ports. Review inferred memory widths during Vivado synthesis. This is a resource estimate for the ATG top, excluding the AWS shell and clock crossing. No placed timing or post-map functional equivalence is claimed.

## Executor

R1_SHORT uses a signed 65-bit sum in ISSUE, faults before writeback outside the symmetric range, and issues the two independent product logarithms on adjacent clocks. The dependent exponent and reductions remain ordered. The profile counts state 6 RESPONSE plus states 72 and 73 for paired waits in this shared build. Opcode totals include every clock, including command handling. The fixed-bandwidth core and the shell-facing AXI model have different memory behavior. Compare each with its own baseline.

The [fixed-bandwidth traces](r1_local/inference.json) used BOS 151646, then decisions 692 and 151649. Each run accepted 169,027,168 weight beats, wrote 7,168 KV beats and read 10,752. The outputs matched the independent integer references across 56 layer vectors and two full logit vectors. Both binaries had SHA-256 ba8f1e047a5e46814e05c0eafc11ead991a19dabaec359316c1726b73e30b17a.

| Clocks | Original | Short path |
|---|---:|---:|
| Entire two-decision run | 151,235,569 | 139,245,844 |
| RESPONSE state | 37,479,768 | 22,666,584 |
| Paired waits | 0 | 4,214,784 |
| All arithmetic waits | 37,479,768 | 26,881,368 |
| SwiGLU total | 27,095,264 | 20,070,624 |
| Query and key rotation total | 6,729,960 | 4,528,817 |
| Down projection total | 27,447,504 | 27,447,504 |

Wait clocks fell 28.28% and total clocks fell 7.93%. SwiGLU accounted for 18,063,360 original response clocks and saved 7,024,640 total clocks. Down projection and both long gate and up projection passes remain large. Any frequency drop exceeding 7.93% would erase the isolated latency improvement.

## Weight precision

The existing integer runner replayed six prompts with the [8](r1_local/log8.json), [6](r1_local/log6.json) and [4](r1_local/log4.json) bit substitutions on 197 projection matrices. Each codebook reserves zero and uses one sign bit with a uniform log2 grid from −11 to −1, rounding into the existing lookup table. Magnitudes below 2⁻¹² become zero. Embedding lookup, biases, normalization and accumulation stay unchanged. Relative L2 compares the full first logit vector per prompt against the original integer model.

| Bits | First decision identical | Whole sequence identical | Relative L2 range |
|---:|---:|---:|---:|
| 8 | 5/6 | 5/6 | 7.43–13.65% |
| 6 | 6/6 | 5/6 | 14.96–25.28% |
| 4 | 0/6 | 0/6 | 79.22–160.95% |

This small sensitivity test shows why first-token agreement is insufficient. No low-bit candidate preserved every sequence. No bytes were repacked and no speed gain was measured. Before changing RTL, calibrate per-channel ranges and test held-out likelihood and longer generation.

## Custom silicon

[Cell mapping](r1_local/asic.json) uses Yosys 0.69 and ABC with the [Nangate45 typical library](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/blob/master/flow/platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib), a BUF_X1 driver, 5 fF load, zero wire load and a 1,000 ps target. Each lane accepts one product each cycle with a signed 32-bit Q14 accumulator. Pipelining adds one cycle before accumulation. Areas include registers. The reported delays are ABC combinational estimates with no route, setup, skew or clock uncertainty.

| Pre-encoded lane | Direct µm² | Direct ps | Pipelined µm² | Pipelined ps |
|---|---:|---:|---:|---:|
| INT8 Q7 | 992.446 | 1,368.10 | 937.650 | 998.34 |
| BF16 inputs | 1,104.432 | 2,101.34 | 1,135.022 | 1,313.56 |
| Signed Log8 | 698.782 | 1,755.81 | 722.722 | 990.99 |

Pipelined Log8 saved 22.9% cell area versus INT8 at similar estimated delay. That permits roughly 1.30× as many lanes in a fixed arithmetic-only area, assuming free routing and enough data. The 7 ps difference cannot establish a clock advantage. Encoders, memory, control, scaling, power, physical design and the rest of the R1 datapath are excluded. A useful next comparison includes SRAM and converters at equal delivered model quality.

[Arithmetic replay](r1_local/accuracy.json) used 16 positions and the first 64 rows of each layer-zero Q, K and V matrix. Both schedules checked every prefix against an independent integer calculation, 4,718,592 products per lane per schedule. Relative L2 against FP64 dot products was 0.73%, 2.60%, 6.06% for Log8, 0.51%, 3.06%, 7.45% for INT8 and 0.31%, 0.54%, 0.64% for BF16. Inputs were separately max-normalized. BF16 products truncate into Q14 and do not use a floating-point accumulator. The lane uses a 1/8-octave Log8 code for both operands, distinct from the weight-only sweep.

## Training

The [matched layer-zero CPU rerun](r1_local/block.json) measured six pairs after warmup on a 16-position regression workload. The signed-log median was 3,655.06 ms per SGD step versus 267.92 ms for BLAS, 13.64× slower. Signed-log forward and loss took 1,240.02 ms and backward took 2,277.50 ms. Simulation and mapping jobs were active concurrently, so prefer the [earlier controlled study](R1_SOFTWARE.md) for general comparisons.

The [hybrid update](r1_local/training.json) reused the signed-log CPU kernel with an FP64 check and the existing B1 optimizer RTL. It fed new weights and moments into step two. All 2,359,296 binary32 words matched the optimizer emulator. All 393,216 key projection weights changed on each step. Regression loss fell from about 1,174,448 to 1,173,013 on the same target. This checks update mechanics only.

One scalar optimizer took 5,898,240 simulated cycles per step, or 15 per weight. At a hypothetical 100 MHz this component alone would take 58.98 ms, excluding memory and gradients. The 64 inference lanes do not implement 64 optimizers. The previous GPU full-model SGD time of 116.77 ms for three positions covers a different workload. FPGA training time remains unmeasured. Full backward, optimizer state traffic and repacking must be included in a matched training measurement.

## Next hardware gates

1. Use a fresh HDK checkout at c0671419010779e0ebcc136987ba2c8fd167b063 and the [shell procedure](R1_CLOUD.md#reproducing-the-aws-shell-work). Export R1_SHORT=1 and R1_BUFFERED=1, choose variant ref_h0 and explicitly set recipe=H0. The preparation script prints the recommendation. The build command must pass --clock_recipe_hbm=H0. Verify actual clocks of 100 MHz for R1 and 250 MHz for HBM.
2. Run the real XPM control test with one accepted write and three reads. Require routed setup, hold, pulse width, routing and DRC checks before packaging. One build first. Preserve the previous image for diagnostics.
3. Recheck staging and full readback, launch once and require status 0x2f, tokens 692 and 151649, and 169,027,168 accepted weight beats. Record core and host times separately across repeated runs. Compare against the same GPU workload. No automatic cloud launch is scheduled.

## Reproduction

From the repository root use Verilator 5.054, Yosys with read_slang, a C++ compiler and the existing R1 Python environment. Use the pinned /tmp/eml-r1 checkpoint with integer.json and integer.pt, [channel images and fixtures](R1_FIXED.md), and an executable scratch filesystem. The ASIC script verifies a pinned SHA-256 and downloads the public library if cells.lib is absent. Use a clean worktree to regenerate results. The runner writes under docs/research/r1_local.

```bash
bash hardware/r1_local/run.sh "$scratch" control "$fresh_hdk"
bash hardware/r1_local/run.sh "$scratch" inference "$image" "$fixture"
bash hardware/r1_local/run.sh "$scratch" precision
bash hardware/r1_local/run.sh "$scratch" silicon
bash hardware/r1_local/run.sh "$scratch" training
python -m pytest -q tests/test_r1*.py tests/test_deepseek_r1.py tests/test_integrated_b1_b2_training.py
```
