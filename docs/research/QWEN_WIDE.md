# Sharing a weight between two sets of EML lanes

**The 64-lane design used 43.97% fewer projection cycles for the four-token prompt.** The 32-lane queue alone saved 1.68%. All three designs took the same cycles for the next token. The host still runs dynamic attention, KV handling, normalization and nonlinearities. These are local Verilator results for the fixed projections.

## What changed

The [original tile](QWEN_TILE.md) reads one column of 32 weights and applies it to four positions in turn. It waits for a single result buffer to drain. The queued version reserves space before the final product and holds up to four groups of 32 results, including those still in flight. The sink still accepts at most one value per cycle.

The wide version broadcasts the same 448 weight bits to two sets of 32 lanes. Separate even and odd activation stores supply positions 0 and 1 together, followed by 2 and 3. Each lane keeps two running sums. Each pair reserves two queue slots and retires in position order. For a single position only the first 32 lanes do useful work. Both read ports remain 256 bits wide. All three designs use EML throughout the projection bank.

## Pretrained replay

The local 494M Qwen checkpoint answered `2+3=` with token 20 (`5`), then token 11 (a comma) after a cached step. Both queued runs matched the [original replay](qwen_tile.json) across 48 layer hashes, two logits hashes and 1,824,512 checked rows per design. Both saved logits arrays also matched byte for byte. This is one short numerical regression.

| Bank cycles including activation loads and command starts | Original 32 | Queued 32 | Queued 64 |
|---|---:|---:|---:|
| Four-token prefill | 52,880,771 | 51,989,771 | 29,630,363 |
| Prefill speedup at equal clock | 1.000× | 1.017× | 1.785× |
| Single-token cached decode | 17,678,819 | 17,678,819 | 17,678,819 |
| Weight bytes per phase | 866,256,384 | 866,256,384 | 866,256,384 |

The 24 layers each use 92 four-position commands at depth 896 and seven at depth 4864. The final vocabulary projection uses 1,187 single-position commands. The measured prefill totals agree with the independent sum below. The last two terms cover activation loading and command start.

```text
24 × (92 × C896 + 7 × C4864) + 1187 × 4160 + 725888 + 3563
(C896, C4864) = (15380, 78895), (15005, 78520), (7839, 39610)
```

Queueing removes 468 blocked cycles per ideal four-position command. The final drain absorbs 93 of those, leaving 375 cycles saved per command. Doubling the arithmetic then gives a further 1.755× prefill speedup at equal clock.

## When the gain shrinks

Each row sums 28 four-position commands including loads and starts. Each design also ran 112 single-position cases, for 224 positive passes per design. Each four-position sweep produced 14,336 values from 564,928 beats. The issue counter counts 32-lane operations. Divide it by two for physical issue cycles on wide four-position jobs only.

| Simulated condition | Original 32 | Queued 32 | Queued 64 |
|---|---:|---:|---:|
| Ideal | 1,365,958 | 1,355,458 | 710,394 |
| Variable latency | 1,388,491 | 1,377,991 | 732,927 |
| Slow second port | 1,438,290 | 1,427,790 | 1,252,054 |
| Fixed sink stalls | 1,816,548 | 1,473,940 | 1,151,380 |

With a slow second port, input starvation rose from 86,864 to 556,192 cycles. The wide speedup over the original fell from 1.923× to 1.149×. For the sink test all three designs wait through tick `9 × depth + 1000` for four positions or `2 × depth + 1000` for one, then accept every fourth tick. The wide producer spends more time blocked than the queued 32-lane producer while finishing sooner. Earlier output-dependent stall timings are unsuitable for this comparison.

Clock frequency matters. To beat the original bank on elapsed projection time, the wide bank must sustain more than 56.0% of its clock on the full ideal prefill replay, or 87.1% on the slow-port fixture. These thresholds come from dividing wide cycles by original cycles for each workload. For one-token decode, any clock reduction makes the wide bank slower.

## Hardware costs

Native Yosys XCUP mapping checked for arithmetic operators before and after synthesis and for DSP cells after mapping. Both queued designs passed. The original column uses the prior tile mapping.

| Mapped resource | Original 32 | Queued 32 | Queued 64 |
|---|---:|---:|---:|
| Logic LUTs | 46,479 | 46,784 | 99,186 |
| Flip-flops | 15,026 | 12,787 | 34,167 |
| SRL16E | 3,106 | 3,106 | 2,114 |
| RAM32M16 | 47 | 207 | 41 |
| RAM64M8 | 16 | 16 | 16 |
| RAMB36E2 | 16 | 16 | 32 |
| URAM288 | 11 | 11 | 12 |
| DSP | 0 | 0 | 0 |

**Prefer queued 32 for a compact bank.** It adds 305 logic LUTs and 160 RAM32M16 cells over the original tile. Queued 64 is a latency option. Its 99,186 logic LUTs exceed even the 70,263 used before the tile optimization. At equal clock the wide design buys 1.785× prefill throughput for 2.134× the original tile's logic LUTs, or 16.4% less prefill throughput per logic LUT. This rough comparison excludes LUT fabric used for shift registers and distributed RAM. Physical area and energy need separate measurement. The build flags keep both variants opt-in.

The matched switching traces cover two commands, 1,024 results and 5,137,175 read-data bit transitions each. Including reset they span 117,319, 116,569 and 70,493 cycles respectively. [Structural checks](QWEN_WIDE_TIMING.md) found 84 generic gates on the longest path in both queued variants. Routing, clock frequency, power, time to first token and tokens per second remain unmeasured.

## Reproduction

Use the [packed image](QWEN_PREPACKED.md), checkpoint with unseen.dots, local Python environment, Verilator with SAIF and native Yosys with read_slang. The driver accepts stages sim, model, map, activity and collect individually or runs all in order.

```bash
hardware/qwen_hbm/wide.sh /tmp/eml-qwen /tmp/eml-prepacked /tmp/eml-wide all
.venv/bin/python -m pytest -q tests/test_qwen_wide.py
for variant in q32 q64; do
  QWEN_TILE_SIM="/tmp/eml-wide/$variant/obj/Vhbm_bank" QWEN_PREPACKED=/tmp/eml-prepacked \
    .venv/bin/python -m pytest -q tests/test_qwen_tile.py
done
```

The [collector](../../experiments/eml_lm_scaling/qwen_wide.py) checks work, schedules, faults, mid-load shape changes, activity, cell counts and inference against the prior evidence. The driver writes a fresh qwen_wide.json in the work directory. The regression suite reads the [archived report](qwen_wide.json). Mixed lengths 2, 3, 4, 5, 7, 8 and 9 exercise distinct vectors and partial groups.
