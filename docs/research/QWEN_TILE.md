# One weight stream for four prompt positions

**The 32-lane EML bank reads each transformer weight once for four prompt positions.** It keeps four running sums per lane and uses the same arithmetic pipeline for each position in turn. This saves memory reads. The lane still computes four products. The biggest benefit appears when the memory ports cannot keep up.

See the [follow-up with result queues and 64 lanes](QWEN_WIDE.md) for the matched fixed-sink comparison.

## Pretrained replay

The [driver](../../experiments/eml_lm_scaling/qwen_hbm_inference.py) runs the same 494M-parameter checkpoint, packed 14-bit weights, two 256-bit read ports and greedy `2+3=` test as the [activation reuse study](QWEN_REUSE.md). The comparison uses EML in both columns.

| Four-token prefill | Previous 32 lanes | Four positions per weight |
|---|---:|---:|
| Weight bytes with headers | 2,748,495,360 | 866,256,384 |
| Commands | 10,691 | 3,563 |
| Activation words loaded | 983,936 | 725,888 |
| Dot terms | 1,567,440,896 | 1,567,440,896 |
| Cycles waiting for input data | 5,548,629 | 1,849,197 |
| Bank cycles including preload and start | 56,153,315 | 52,880,771 |

**Prefill weight traffic fell 68.48% and cycles fell 5.83%** with ideal memory responses. Each transformer matrix saves three of four passes. The final vocabulary projection already ran only for the last position. A single cached decode still reads 866,256,384 bytes and uses 17,678,819 cycles. Single-sequence generation offers no other simultaneous position to share those reads.

All 1,824,512 fixed-projection outputs matched the CPU integer implementation. The 48 layer hashes, both logits hashes and token choices (`5`, then a comma) matched the previous EML run. This is one prompt and two decisions. The host still performs embeddings, input encoding, normalization, RoPE, dynamic attention, nonlinearities, residuals and cache management. Cycle totals exclude host work. Neither phase measures end-to-end latency.

## What the hardware does

- The controller selects one or four positions at the start of preload. It sends full vectors in position order. A retained vector group can be reused only with matching tag, depth and position count. Query, key and value now reuse one four-position input, as do gate and up. Remainders of one to three positions run as singles.
- The [unpacker](../../hardware/qwen_hbm/hbm_bank.sv) holds each column until the last position consumes it. Each lane keeps separate accumulation history for the four positions. Bubbles leave that history intact. A shared shifter converts the finished sums to Q32.32 as they drain. The output includes the position and row index.
- Each [pair of lanes](../../hardware/qwen_hbm/tile_bank.sv) shares a two-port 512-entry exponential ROM. The [packer](../../hardware/qwen_hbm/pack_exp.py) omits the known leading one of the Q30 base and stores a six-bit correction to a shift-and-add prediction of the slope. All 512 original bases and slopes reconstruct exactly. Each ROM word shrinks from 64 to 36 bits. Arithmetic still uses shifts, adds, comparisons and table reads.
- The CPU reference checks the combined peak bound before sending any commands. A separate controller must enforce that contract for other images. For nonzero peaks the floor of their combined log2 value must be at most 50 for 896 terms or 47 for 4,864. RTL flags actual arithmetic overflow and invalid commands. It does not enforce the host's stronger conservative bound.

## Resource tradeoff

| Native Yosys 0.69, XCUP | Previous EML | Four-position EML |
|---|---:|---:|
| DSP48E2 | 0 | 0 |
| LUT1–LUT6 | 70,263 | 46,479 |
| Flip-flops | 16,281 | 15,026 |
| SRL16E shift registers | 834 | 3,106 |
| RAMB36E2 | 37 | 16 |
| URAM288 | 8 | 11 |

**Logic LUTs fell 33.85% and block RAMs fell 56.76%.** Shift registers also occupy LUT fabric. The count of logic LUTs excludes those and distributed RAM. The design trades 21 block RAMs for three additional UltraRAMs to hold four vectors. Counting nominal dedicated memory capacity, the totals are 3,636 Kibit and 3,744 Kibit respectively, a 2.97% increase. The larger activation buffer offsets the ROM savings.

The separate [conventional control](QWEN_REUSE.md) used 52,119 logic LUTs, 770 shift registers, 32 DSPs, five block RAMs and eight UltraRAMs. It processed one position per weight read. This comparison does not isolate arithmetic efficiency. A four-position control would need the same buffering and output policy.

The native mapping script rejected multiplier and MAC cells before and after mapping and required zero DSP48 cells. Yosys emitted memory port resizing warnings. Source RTL passed simulation. Post-mapping equivalence, routing and physical area remain open.

## Sensitivity to the memory system

The two widths use layer 21 query and down-projection fixtures, with inputs A and B arranged as AABB and BABA. Each mode checks 14,336 outputs. The previous-bank column uses four times the corresponding single-position sweep, with the same aggregate input counts. These are fixture comparisons, separate from the full-model replay.

| Traffic | Previous cycles × 4 | Four-position cycles | Ratio |
|---|---:|---:|---:|
| Ideal | 1,402,456 | 1,365,958 | 1.027× |
| Variable latency | 2,207,564 | 1,388,491 | 1.590× |
| Second port delivers one beat per three clocks | 4,162,748 | 1,438,290 | 2.894× |
| Blocked sink | 1,455,288 | 1,730,485 | 0.841× |

Counts include preload and start. The blocked-sink test changes hold duration with the amount of work per command and responds to output validity. Its ratio only describes that stress policy. The bank has a single 32-row result buffer. Waiting for it costs 468 clocks per four-position command even under ideal traffic, or 1,111,968 clocks across the 2,376 non-head prefill commands. A queue could recover at most 2.10% of the measured prefill cycles by removing those waits alone.

Both widths passed the original fault cases, rejected stale position counts, and switched from single to four positions and back without reset. Additional tests compare 68,096 outputs on batches of 2, 3, 4, 5, 7, 8 and 9, including zero, tiny negative, constant and random vectors.

## Timing and switching

The [matched timing flow](QWEN_TILE_TIMING.md) uses a 4 ns target. Local structural checks found the same longest generic path depth of 84 gates in both versions. The simulated activity traces use a 4 ns stimulus clock and include reset, preload and drain. Each trace covers 1,024 checked outputs from a 128-row block of each width on the same BABA inputs. Read-data transitions across the two AXI inputs fell from 20,548,463 to 5,137,175. The counter measures those input pins only. It excludes internal capacitance, glitches, other memory logic and external HBM energy. Vivado and a board were unavailable, so routed frequency, watts and joules per token are unknown.

## Reproduction

Use the original checkpoint with `unseen.dots`, the [prepacked image](QWEN_PREPACKED.md), Verilator with SAIF support, PyTorch and native Yosys with read_slang. The [runner](../../hardware/qwen_hbm/tile.sh) accepts individual stages `sim`, `model`, `map`, `activity` and `collect`. The [recorded results](qwen_tile.json) include the RTL fixture counters, synthesis cells and hashes.

```bash
hardware/qwen_hbm/tile.sh /tmp/eml-qwen /tmp/eml-prepacked /tmp/qwen-tile
QWEN_PREPACKED=/tmp/eml-prepacked QWEN_TILE_SIM=/tmp/qwen-tile/obj/Vhbm_bank \
  .venv/bin/python -m pytest -q tests/test_qwen_tile.py
```
