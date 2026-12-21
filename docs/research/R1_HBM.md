# DeepSeek R1 Distill through simulated HBM and arithmetic RTL

The pinned [1.5B Qwen distill](DEEPSEEK_R1.md) completed the five input positions of `2+3=` and one cached step. It produced `5` and then `,`. The new path runs the projections for **every** input position through the memory controller. The earlier direct tile test only replayed the last position. Both tests use the vocabulary head on the final position.

## What ran

The 32-lane queued bank reads two simulated AXI ports. The offline packer checks the round trip of every 14-bit code and peak header for 197 matrices. Each channel holds 1,352,217,344 bytes. The R1 build selects depths 1,536 and 8,960. Four mid-load shape changes were rejected. The conventional MAC comparison stays disabled.

The separate stream RTL executes the arithmetic primitives for activation encoding, RMSNorm, RoPE, scaled causal attention, softmax, SwiGLU and bias and residual addition. The host schedules primitives and projections, handles signs, shifts, peak selection, indexing, embeddings, masks, KV storage and argmax, and prepares constants including rotary coefficients. This is host-driven co-simulation. Autonomous FPGA inference still needs hardware control and memory integration.

## Measurements

| Counter | Five-position prefill | One cached step |
|---|---:|---:|
| 128-row commands | 26,387 | 6,227 |
| Projection rows | 3,377,536 | 797,056 |
| 32-lane issue cycles | 212,011,008 | 48,236,544 |
| Activation loads | 1,901,056 | 381,440 |
| Total bank cycles | 220,631,727 | 50,179,375 |

Five Verilator processes accelerated simulation by handling distinct prompt positions. Bank cycles sum the work of all workers including starts and loads with ideal memory responses. The single arithmetic stream separately recorded 89,430,990 cycles across the two phases, 1,806,336 dynamic attention terms and zero arithmetic errors. Neither counter includes host overhead. There is no measured end-to-end clock, tokens/s or power.

[Recorded results](r1_hbm.json) summarize exact agreement with a separate integer software run across 394 projection tensors, 56 layer outputs, 112 key and value tensors and two full logits vectors. The reference shares scheduling code. The digest checks cover this prompt and precision only. The metrics array records command cycles, starved cycles, beats across both channels, issues, loads and commands.

Separate Yosys XCUP mappings checked for forbidden arithmetic cells and DSPs. The bank used 41,340 LUT1–6 cells, 16 RAMB36E2 and 10 URAM288. The stream used 4,859 LUT1–6 cells and two RAMB36E2. Both mapped with zero DSPs. Routing and timing closure remain open.

## Reproduce locally

Use the pinned checkpoint and Python environment from the [R1 report](DEEPSEEK_R1.md), Verilator, a C++ compiler and native Yosys with read_slang. Provide a fresh scratch directory with at least 3 GB for the packed image. Keep scratch files outside the repository.

```bash
YOSYS=yosys hardware/qwen_hbm/r1.sh /tmp/eml-r1 /tmp/r1-image /tmp/r1-build
.venv/bin/python -m pytest -q tests/test_r1_hbm.py
```

The wrapper writes the regenerated report under the build directory. The tests use the archived report. See also [local CPU and GPU measurements](R1_BENCHMARK.md).
