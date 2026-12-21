# Two HBM2 read ports feeding 32 Qwen lanes

The [integrated bank](../../hardware/qwen_hbm/hbm_bank.sv) reuses two [B2 streamers](../../hardware/eml_training/b2_claude_hbm_streamer/eml_hbm2_pingpong_streamer.v). It reads the [preconverted image](QWEN_PREPACKED.md) through two 256-bit AXI interfaces in simulation. The source is a pair of files served by a Verilator testbench. The memory interface, buffers, unpacker, arithmetic and result drain are RTL. No board, physical memory controller or cloud service was involved.

This page records the original reload policy. See [activation reuse and the MAC comparison](QWEN_REUSE.md) for the subsequent tagged interface, lower cycle counts and matched hardware results.

## How the data moves

1. Convert the checkpoint once. Each port's file contains 433,128,192 bytes. Another 143,104 bytes hold vector parameters. Matrix weights use 14 bits each. Two 512-bit headers per 32 rows carry the signed Q18 log peaks needed for dynamic scaling.
2. Preload one 896- or 4,864-element activation vector. The bank stores 34-bit signed-log codes, tracks their peak, then generates descriptors for 128 output rows. Bases are byte addresses in independent port address spaces and must be 32-byte aligned.
3. Each streamer issues up to eight concurrent reads with at most sixteen beats per burst and splits at 4 KiB boundaries. A pair of 512-beat buffers per port lets a new tile arrive while the previous tile is read. A four-entry paired FIFO accounts for two cycles of registered memory latency. Both sides release a buffer half after the last paired read.
4. The unpacker turns seven 512-bit payload beats into eight 448-bit columns. Each column feeds 32 weight codes to the [dot bank](../../hardware/qwen_stream/bank.sv), with the same activation broadcast to each lane. Link credit throttling is disabled inside the arithmetic bank. Availability now depends on the two AXI sources.
5. A 32-element result buffer drains one signed 64-bit output per accepted clock. A stalled consumer can delay completion of the next group. The baseline reloads the same activation vector for each 128-row command.

## Model replay

The [inference driver](../../experiments/eml_lm_scaling/qwen_hbm_inference.py) used the bank's returned integer outputs for every fixed matrix in all 24 layers and the tied vocabulary head. Across the two passes it compared 1,824,512 row results against the CPU integer kernels before passing them downstream. The CPU also handled activation encoding, embedding lookup, dynamic attention with strictly visible inputs, RoPE, normalization, nonlinearities, biases, residuals and cache control. Neither phase computed online logarithms of static weights.

For the four-token input `2+3=`, the model returned `5` and then a comma. Both decisions, 48 block output hashes and two complete logit hashes matched the earlier [single-stream reference](qwen_fixed.json). The second pass used the first pass's predicted token and retained KV cache. This example checks execution fidelity. It does not measure task accuracy.

| Ideal AXI replay | Four-token prefill | One cached step |
|---|---:|---:|
| Projection calls | 169 | 169 |
| 128-row commands | 10,691 | 3,563 |
| Signed dot terms | 1,567,440,896 | 493,961,216 |
| Weight bytes including headers | 2,748,495,360 | 866,256,384 |
| Command cycles | 55,158,688 | 17,493,112 |
| Activation load cycles | 12,245,632 | 3,859,072 |
| Start cycles | 10,691 | 3,563 |
| **Total bank cycles** | **67,415,011** | **21,355,747** |
| Useful terms per total bank cycle | 23.25 | 23.13 |

These figures exclude the CPU operations above, inter-command scheduling delays and loading the image into a device. They cannot be converted to measured first-token latency, tokens per second or a speedup against the old full arithmetic trace. The transfer tests below stress stalls on selected projections only.

**Next local optimization.** The cached step spends 18.1% of bank cycles reloading activations. Loading once per projection would require 169 loads including the head. Query, key and value projections share an input, as do the gate and up projections, so further reuse is possible. Holding each vector across output commands would reduce the load count from 3,859,072 words to 24 × (6 × 896 + 4,864) + 896 = 246,656 words. That would save up to 16.9% of the measured bank cycles before accounting for any new scheduling overhead. Prefill also rereads non-head weights for each position. Replaying each weight tile across four inputs would reduce ideal prefill weight traffic to one matrix-image pass.

## Transfer tests

The [bench](../../hardware/qwen_hbm/bench.cpp) checked all 896 rows of layer 21's query and down projections against the original integer implementation. It used the peak and last-query activations from each projection. That gives 28 commands and 3,584 distinct row checks. All 14,336 output checks across four traffic patterns matched exactly. The two arithmetic implementations produced identical traces. [Recorded evidence](qwen_hbm.json) contains the counters and failure controls.

| Read and output behavior | 896 terms/row | 4,864 terms/row | 896 including preload | 4,864 including preload |
|---|---:|---:|---:|---:|
| Ideal | 27.57 | 31.04 | 22.68 | 24.98 |
| Variable latency | 17.82 | 19.36 | 15.64 | 16.82 |
| Second port limited to one beat every three clocks | 9.74 | 10.08 | 9.05 | 9.35 |
| Stalled output | 24.74 | 30.33 | 20.73 | 24.52 |

All entries are useful dot-product terms per simulated clock, calculated as total terms divided by total cycles. Command cycles cover descriptor setup, DMA, filling, arithmetic and result drain. The last two columns add one activation per clock and one start clock per command. The earlier [credit model](QWEN_FIXED.md) gave 31.99 terms per clock on a wide projection with 64 bytes per cycle. Startup, delivery and result handling explain why that figure was optimistic.

The ideal source returns bursts in order starting one clock after acceptance if the port is free. Variable latency uses a seeded 15–62 clock eligibility delay, 25% address stalls, 20% data gaps and newest-eligible-first arbitration. The slow-port run uses the same delay and address stalls with a three-clock cadence on port 1. The blocked sink holds the first result for at least one vector length plus 240 clocks, then accepts roughly one in four. These are sensitivity tests. No profile is calibrated to a physical HBM controller.

## FPGA mapping

The complete two-port bank mapped to **70,389 LUT primitives, 16,248 flip-flops, 37 RAMB36E2, eight URAM288 and zero DSP blocks** in YoWASP Yosys 0.71 for XCUP. The isolated [32-lane dot bank](QWEN_FIXED.md) used 65,267 LUTs. The integrated design adds 5,122 LUTs (7.8%) under this flow. The pre-map check rejects multiplier, divide, power and multiply-accumulate cells. Shift-add products still consume logic.

A second run with native Yosys 0.69 mapped 70,311 LUTs and the same flip-flop, memory and DSP counts. The native mapper printed 80 port-width adjustment warnings on inferred memories. These results are structural estimates from synthesis with I/O pads excluded. The simulations exercised RTL before mapping. A routed design still needs device-specific timing checks and data validation.

## Fault and restart contract

For this baseline tie `reuse` and `act_tag` low and pulse start after a fresh activation preload accepted through `act_ready`. The FINISH status cycle has busy low and does not accept a command. Results are provisional until done. On a read fault, discard the whole command, continue servicing the AXI reads and accepting sink data, then reset after busy drops. A slave that never completes requires a coordinated fabric reset or external timeout.

Each width rejected unaligned and overflowing addresses and a short preload before issuing traffic. Early and late read errors and malformed last flags latched a fault and never returned success. The bench completed the outstanding transfers before resetting and executing a fresh valid command. These seven cases per width exercise flags on otherwise complete transactions. They do not test a permanently missing beat.

## Reproduction

Use the same offline checkpoint directory and `unseen.dots` from [the integer runner](QWEN_FIXED.md), a repository virtual environment with PyTorch and YoWASP Yosys, Verilator and a C++17 compiler. The licensed Vivado route is separate. Run from the repository root.

```bash
bash hardware/qwen_hbm/run.sh /tmp/eml-qwen /tmp/eml-hbm-replay all
.venv/bin/python -m pytest -q tests/test_qwen_hbm.py tests/test_qwen_prepacked.py
```

The [runner](../../hardware/qwen_hbm/run.sh) also accepts individual stages `image`, `sim`, `decode`, `map` and `collect`. For an optional second mapping, run `hardware/qwen_hbm/synth_native.sh > /tmp/eml-hbm-replay/native.json` with native Yosys on PATH and repeat the collect stage. The model, packed files, fixtures and build products stay in temporary storage. For frequency and timing evidence see [timing checks](QWEN_HBM_TIMING.md).
