# How many legacy EML lanes can a weight link feed?

**At 64 bytes per cycle, 16 lanes gave the highest throughput of the six widths tested** on a synthetic 128 × 896 key projection. They delivered 15.010 useful terms per cycle. With 128 lanes the same link delivered 14.793. At unlimited bandwidth the 128-lane array reached 111.132 terms per cycle.

This is a **legacy Q8.24 bandwidth and control study**. It reuses the [mode-2 training lane](../../hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v) with 34-bit signed natural-log operands and a 48-bit accumulator. The [Q18 Qwen bank](../../hardware/qwen_stream/bank.sv) has different arithmetic, per-row scale traffic and parallel results. These measurements apply only to the [legacy array](../../hardware/eml_array/eml_lane_array.v). Qwen2.5-0.5B supplies matrix dimensions. All operands here are synthetic.

## Measured throughput

Each row below covers the same 114,688 terms. Cycles count the running interval through completion, including FIFO startup, stalls, pipeline drain and serial result delivery. Reset, start and the 896-cycle activation preload are excluded. The link carries packed weights only. Throughput counts real row positions, including zero-valued terms, and excludes padding.

| Lanes | Weight B/cycle for full issue | Unlimited cycles | Unlimited terms/cycle | Unlimited utilization | 64 B/cycle cycles | 64 B/cycle terms/cycle | 64 B/cycle starved cycles |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 4.25 | 114697 | 1.000 | 99.99% | 114698 | 1.000 | 2 |
| 4 | 17 | 28684 | 3.998 | 99.96% | 28685 | 3.998 | 2 |
| 16 | 68 | 7192 | 15.947 | 99.67% | 7641 | 15.010 | 450 |
| 32 | 136 | 3624 | 31.647 | 98.90% | 7657 | 14.978 | 4034 |
| 64 | 272 | 1864 | 61.528 | 96.14% | 7689 | 14.916 | 5826 |
| 128 | 544 | 1032 | 111.132 | 86.82% | 7753 | 14.793 | 6722 |

One activation is broadcast per issue. Each of N lanes consumes a 34-bit weight, giving a steady-state ceiling of min(N, 8B/34) terms per cycle at B bytes per cycle. At 64 B/cycle that ceiling is 15.059. The wider arrays spend more cycles waiting for a whole beat and have a longer final drain. At 128 lanes even 512 B/cycle falls short, yielding 105.315 terms per cycle.

The cycle counts can be checked independently. For T terms in full tiles, long enough rows to hide intermediate result transfers, an always-ready sink and a continuously valid source, let M = T/N. Unlimited supply takes M + N + 8 cycles. A finite link takes max(M, ceil(34T/(8B))) + N + 9 cycles because the credit bucket starts empty. The last N + 7 cycles follow the final issue. For example, the unlimited 128-lane case has 896 issues, one initial empty FIFO cycle and 135 drain cycles. Charging a fresh preload brings that job to 1,928 cycles before reset and start.

### Useful terms per cycle across the full sweep

| Link B/cycle | 1 lane | 4 lanes | 16 lanes | 32 lanes | 64 lanes | 128 lanes |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 0.941 | 0.941 | 0.941 | 0.941 | 0.941 | 0.940 |
| 8 | 1.000 | 1.882 | 1.882 | 1.881 | 1.880 | 1.878 |
| 16 | 1.000 | 3.763 | 3.762 | 3.760 | 3.756 | 3.748 |
| 32 | 1.000 | 3.998 | 7.517 | 7.509 | 7.493 | 7.462 |
| 64 | 1.000 | 3.998 | 15.010 | 14.978 | 14.916 | 14.793 |
| 128 | 1.000 | 3.998 | 15.944 | 29.797 | 29.551 | 29.072 |
| 256 | 1.000 | 3.998 | 15.944 | 31.638 | 58.011 | 56.192 |
| 512 | 1.000 | 3.998 | 15.944 | 31.638 | 61.495 | 105.315 |
| 1024 | 1.000 | 3.998 | 15.944 | 31.638 | 61.495 | 111.024 |
| Unlimited | 1.000 | 3.998 | 15.947 | 31.647 | 61.528 | 111.132 |

At 128 and 256 B/cycle, the best widths tested move to 32 and 64 lanes respectively. At 512 B/cycle, 128 lanes win despite occasional starvation.

Changing FIFO depth from 2 to 8 to 32 beats had no effect in the 18 depth trials. Occupancy peaked at one beat. At 16 lanes the matched link (68 B/cycle) took 7,193 cycles and a roughly 10% short link (61.125 B/cycle) took 8,000. At 128 lanes the corresponding results were 1,033 cycles at 544 B/cycle and 1,133 at 489.5 B/cycle. The source continuously offers beats and the credit model limits their average rate. These trials do not measure tolerance of bursty memory latency.

## What the checks establish

All 36 job and width pairs matched the standalone sums with unlimited bandwidth, half the required bandwidth, a 37-bit/cycle link, and an unlimited link with output ready every third cycle. The 60 bandwidth runs, 18 FIFO runs and 72 synthetic projection runs also matched bit for bit.

The standalone flattened lane produces Q8.24 terms. A separate C++ loop sums them in signed 64-bit integers. Exact row equality tests the array's scheduling, sign extension, accumulation and result handling. Both paths share the term arithmetic. A float64 comparison separately checks the decoded operands with a per-row allowance of half a Q8.24 LSB per term plus one part per million of the sum of absolute term magnitudes.

The 131 × 37 edge case includes signed zeros, both operand signs, a zero row and partial tiles. Padded lanes carry flagged zeros, which are removed from the zero count before comparison. The stress input deliberately saturates 18 terms and flushes 47 nonzero terms to zero. Its relative L2 error against float64 is 0.844, so passing the saturation test establishes reproduction of the legacy behavior only.

Short rows expose the output limit. The array copies a completed tile into a shift register that emits one row per accepted cycle. The next completed tile must wait until the register is empty. For 200 one-term rows, increasing width from 16 to 128 reduced unlimited-link cycles from 221 to 210. With the sink accepting every third cycle, the 16-lane pipeline stalled for 563 cycles. Stall and drain counters can overlap.

## Synthetic projection sizes and range

The unlimited-link run includes seven projections and a second scaling of the down projection at every width. The four attention projections also ran at 64 B/cycle. Longer jobs amortize the final serial drain.

| Projection | Rows × inputs | Cycles at 128 lanes, unlimited | Useful terms/cycle |
|---|---:|---:|---:|
| Key, value | 128 × 896 | 1,032 | 111.132 |
| Query, output | 896 × 896 | 6,408 | 125.283 |
| Gate, up | 4,864 × 896 | 34,184 | 127.491 |
| Down, either scale | 896 × 4,864 | 34,184 | 127.491 |

The synthetic down projection deliberately includes a product near 1,081. Without scaling, 567 terms hit the Q8.24 rails and relative L2 error against the original dense product was 0.661. Subtracting a quantized 5 ln(2) reference before exponentiation scales the terms by about 1/32. It eliminated rail hits and reduced relative L2 error against the correspondingly scaled product to 2.10 × 10⁻⁷. Flushes increased from 162 to 4,760. This experiment supplies the scale in advance and excludes any cost of choosing it or rescaling results.

## Logic synthesis

[Saved Yosys results](../../hardware/eml_array/results/array_synth.json) cover the depth-8 array including counters, activation memory and control. The run used Yosys 0.71 with `synth_xilinx -family xcup -noiopad -flatten`. All three configurations had zero `$mul`, `$macc`, `$div` and `$mod` cells in the pre-mapping check.

| Lanes | LUT1–6 | Flip-flops | CARRY4 | BRAM18 equivalents | DSP |
|---:|---:|---:|---:|---:|---:|
| 1 | 1,848 | 1,196 | 297 | 19 | 0 |
| 4 | 6,763 | 2,508 | 546 | 28 | 0 |
| 16 | 25,751 | 7,764 | 1,539 | 64 | 0 |

The LUT column excludes RAM and shift-register primitives. One RAMB36E2 counts as two BRAM18 equivalents. These are pre-placement counts with no routing or timing evidence. The 32-, 64- and 128-lane results are simulation only.

## Reproduce locally

From the repository root with NumPy, pytest, YoWASP Yosys 0.71 and g++ installed, run

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python hardware/eml_array/run_array.py
.venv/bin/python -m pytest -q tests/test_eml_array.py
```

The [driver](../../hardware/eml_array/run_array.py) reuses source-keyed CXXRTL binaries in `/tmp/eml_array_build` and writes [full results](../../hardware/eml_array/results/array_results.json). The optional `--quick` run writes a separate file for 1, 4 and 16 lanes and omits the FIFO and full matrix studies. The tests read the full results, check the long-row timing equation and replay live RTL when the toolchain is present. A separate exact ±257 sum checks accumulation beyond the 32-bit term width. No FPGA clock rate, memory-controller efficiency or end-to-end inference speed is assumed.
