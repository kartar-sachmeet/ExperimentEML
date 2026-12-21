# Earlier weight delivery and smaller EML lanes

**One cached Qwen step took 16,407,353 fixed-projection cycles, down 7.19% from 17,678,819.** Both widths matched the original integer model exactly on the short replay. This run uses the same two simulated 256-bit read ports and the same packed weights as the [queued designs](QWEN_WIDE.md). The fast configuration is opt-in.

## Why it helps

Each command waits for the first memory buffer to fill. Rather than waiting for 512 beats, the two ping-pong buffers now hand off smaller chunks. The existing buffers keep their capacity. The two row lengths use 25 and 54 descriptors, within the existing 64 slots. Both end with 72 beats. The smaller requests cost additional setup time.

| Row depth | Beats per port | Chunk | First arithmetic issue, old → new | Ideal single command, old → new |
|---|---:|---:|---:|---:|
| 896 | 3,144 | 128 | 531 → 165 | 4,160 → 3,794 |
| 4,864 | 17,032 | 320 | 558 → 386 | 20,059 → 19,887 |

The first issue includes descriptor setup and pipeline fill. One phase runs 3,395 short and 168 long commands, so the saving is exactly 3,395 × 366 + 168 × 172 = 1,271,466 cycles. Input starvation dropped from 1,849,197 to 513,261 cycles (72.24%). Extra setup consumed 64,470 cycles of that saving.

## Pretrained replay with ideal memory responses

| Bank cycles including activation load and start | Queued control | Shorter transfers | Reduction |
|---|---:|---:|---:|
| 32 lanes, four-token prompt | 51,989,771 | 50,718,305 | 2.45% |
| 64 lanes, four-token prompt | 29,630,363 | 28,358,897 | 4.29% |
| Either width, cached decode | 17,678,819 | 16,407,353 | 7.19% |

The 494M Qwen checkpoint read `2+3=` and produced `5` and then a comma. Per design, both saved logits arrays matched the prior tile byte for byte. All 48 layer hashes, both logits hashes and 1,824,512 checked rows agreed. Both phases still read 866,256,384 weight bytes each. The host handles dynamic attention, normalization, nonlinearities and the KV cache. These results cover one prompt and one cached continuation step.

**What limits the next speedup?** Only 32 lanes work on a single position. The bank completed 493,961,216 products at 30.11 per cycle, 94.1% of its 32-product ceiling. At the same clock, eliminating every remaining idle cycle could give at most 1.063× more throughput at that width. Even with more active lanes, reading the same bytes over a 64-byte/cycle link requires at least 13,535,256 cycles, limiting the gain to 1.212×. A larger single-stream gain requires fewer external bytes or more sustained bandwidth alongside arithmetic parallelism. Reusing a weight across independent requests can instead increase aggregate throughput.

## When transfers stall

Each cell sums 28 commands including loads and starts. The workload and fixed sink schedule match the previous study. Each design ran 224 positive fixture cases plus fault, stale-cache and mid-load shape controls. Variable and slow-port tests draw pseudorandom delays with the same seeds. Changes in request timing can change which beat sees a delay.

| Workload, old → new cycles | Ideal | Variable latency | Slow second port | Blocked sink |
|---|---:|---:|---:|---:|
| Single, either bank | 350,614 → 343,082 | 551,891 → 552,059 | 1,040,687 → 1,041,763 | 353,260 → 345,756 |
| Four positions, 32 lanes | 1,355,458 → 1,347,926 | 1,377,991 → 1,358,295 | 1,427,790 → 1,379,973 | 1,473,940 → 1,473,940 |
| Four positions, 64 lanes | 710,394 → 702,862 | 732,927 → 713,231 | 1,252,054 → 1,241,944 | 1,151,380 → 1,151,380 |

The equal mix of short and long fixtures differs from the short-row-heavy model. Single-position variable and slow-port totals regressed by 0.03% and 0.10%. For a blocked four-position sink the earlier producer simply waits longer. Keep the larger chunks available until real memory traces establish which policy works best.

## Arithmetic and mapping

The 512 exponential table entries each admit 512 interpolation remainders. Enumerating all 262,144 combinations bounds the integer mantissa between 1,073,741,824 and 2,147,477,974. Its leading one is always bit 30. The new aligner uses this to detect overflow at shifts above 32 and uses a guard bit for right-shift rounding. Invalid mantissas raise an overflow indication. A [SAT check](../../hardware/qwen_hbm/align_proof.sv) proved result and overflow equivalence over all normalized mantissas and all signed 16-bit shifts.

Standalone XCUP mapping with 113 port bits in each case reduced the aligner from 424 to 248 logic LUTs (41.51%). The full-bank numbers include the changed memory controller and logic optimization across module boundaries.

| Lanes | Prior logic LUTs | New logic LUTs | Reduction | RAMB36E2 | URAM288 | DSP |
|---|---:|---:|---:|---:|---:|---:|
| 32 | 46,784 | 41,569 | 11.15% | 16 | 11 | 0 |
| 64 | 99,186 | 88,555 | 10.72% | 32 | 12 | 0 |

Both XCUP synthesis runs passed the checks for multipliers and DSPs. Logic LUT counts exclude shift registers and distributed RAM. Dedicated memory counts are unchanged. Prefer 32 lanes for single-stream decode. The 64-lane bank uses over twice the logic for the same decode cycles, but has lower four-position prefill latency at equal clock.

The longest generic path remains 84 gates in both variants. Word-level paths are 21 and 22 cells. Matched SAIF traces recorded 1,024 outputs and 5,137,175 read-data bit transitions each over 116,031 and 69,955 cycles including reset. The trace writer now closes and is destroyed while the Verilator model is still alive. Both runs exited cleanly. Neither logic depth nor switching traces establish routed frequency or power. Physical latency, tokens per second and energy remain unmeasured.

## Reproduction

Use [the packed checkpoint](QWEN_PREPACKED.md), native Yosys with read_slang and Verilator with SAIF. The fifth driver argument selects the fast configuration in a separate work directory. The default remains the earlier wide comparison.

```bash
hardware/qwen_hbm/wide.sh /tmp/eml-qwen /tmp/eml-prepacked /tmp/eml-fast all fast
.venv/bin/python -m pytest -q tests/test_qwen_fast.py
for width in 0 1; do
  QWEN_TILE=1 QWEN_QUEUE=1 QWEN_FAST=1 QWEN_WIDE=$width hardware/qwen_hbm/timing/paths.sh gates
done
```

The map stage runs [the proof](../../hardware/qwen_hbm/prove_align.sh) and [standalone mapping](../../hardware/qwen_hbm/align_area.sh). The [collector](../../experiments/eml_lm_scaling/qwen_fast.py) verifies the simulator logs against the previous queued controls. The driver writes qwen_fast.json in the work directory. Tests check [the archived results](qwen_fast.json). For Vivado use the [queued timing flow](QWEN_WIDE_TIMING.md) with QWEN_FAST=1 and new activity files. Report directories gain a _fast suffix.
