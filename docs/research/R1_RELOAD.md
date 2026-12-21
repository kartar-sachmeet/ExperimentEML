# Loading new weights while results drain

**Opt-in experiment.** The [array](../../hardware/r1_tile/array.sv) can accept the first beat of a replacement matrix one cycle after accepting the final activation. Set `EARLY_RELOAD=1` only when the producer presents a new matrix after the final intended use of the old one. Default zero preserves the serialized interface. Existing physical checkpoints use the original schedule.

## What we borrowed

- [Gemmini](https://github.com/ucb-bar/gemmini#decoupled-accessexecute) separates loading, execution and storage. We checked which dependency actually forces a wait in R1. Products stop reading weights before results finish leaving the array.
- [SAURIA](https://github.com/bsc-loca/sauria) keeps partial results local in its output-stationary array. R1 already holds each row sum locally. That lets the next load overwrite weights without allocating a second matrix.
- [CVFPU's FMA pipeline](https://github.com/openhwgroup/cvfpu/blob/develop/src/fpnew_fma.sv) uses local readiness to propagate backpressure. Here the weight interface can advance while output is stalled. The output bank must hold its data until accepted.

The experiment uses the existing R1 arithmetic and storage. No external HDL was imported. It compares two schedules within R1, without measuring the three reference projects.

## Why the overwrite is safe

On the final accepted activation, the direct version accumulates the last product and the pipelined version registers it. Later cycles no longer need the old weights. The load remains blocked mid-vector. The first accepted weight invalidates the matrix until beat 256. Simultaneous first activation and reload still give the loader priority. A blocked sum is preserved by the existing zero input on cycles with no accepted activation. If a producer uses weight readiness as a signal that output has drained, it must retain the original mode or count output handshakes separately.

## RTL results

The [testbench](../../hardware/r1_tile/reload_tb.sv) offers replacement data before the final activation and checks old and new results against the existing bit-exact fixture. Each row below includes the first cold load, one replacement and both output drains. The counts were identical across Log8, INT8 and bounded BF16 for each pipeline setting.

| Vectors per matrix | Direct original | Direct early | Pipelined original | Pipelined early |
|---|---:|---:|---:|---:|
| 1 | 578 | 561 | 580 | 562 |
| 4 | 674 | 657 | 682 | 664 |
| 32 | 1,570 | 1,553 | 1,634 | 1,616 |
| 2, deliberately stalled output | 956 | 683 | 956 | 683 |

One direct switch saves 17 clocks, or 2.94% of the one-vector workload and 1.08% of the 32-vector workload. The pipelined switch saves 18. With a long forced output stall all 256 replacement beats overlap pending results. The 28.56% reduction in that synthetic case depends on the chosen stall pattern. The first cold load, resident throughput and arithmetic are unchanged. These results do not predict end-to-end token speed.

A fresh pair of Log8 direct Nangate45 mappings using the parameterized source yielded 49,171 flip-flops in each case. Cell area was 517,840.288 µm² with the feature disabled and 516,227.530 µm² enabled. The disabled mapping differs from the historical 518,752.934 µm² result. Treat the small area difference cautiously. No new physical timing, energy or frequency result is claimed.

## Reproduce

Use the [array toolchain](R1_ARRAY.md#reproduce-locally) and the pinned Nangate45 typical library. From the repository root run

```bash
.venv/bin/python -m pytest -q -s tests/test_r1_reload.py tests/test_r1_array.py
scratch=$(mktemp -d)
for mode in 0 1; do
  R1_EARLY_RELOAD=$mode bash hardware/r1_tile/array_map.sh "$TILE_LIB" "$scratch" log8-direct
done
```

Compare `log8-direct.json` and `early/log8-direct.json`. Before integration, measure how often a production loader has the next weights available during output drain and verify routed timing with the changed ready path.
