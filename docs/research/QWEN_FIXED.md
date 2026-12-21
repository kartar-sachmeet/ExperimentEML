# How many calculators can we keep busy?

**Start with 32 compact lanes if the link can sustain 64 bytes each clock.** That configuration processed 31.99 useful terms per cycle on a real Qwen tile. A 64-lane bank reached 36.56, a 14.3% gain for double the lanes. A 128-lane bank tied 64. The useful width changes with the link. The [raw results](qwen_fixed.json) include every run.

In everyday terms, the calculators need a new number every tick. Giving them shorter numbers made a larger difference here than adding more calculators. A real board could have a different bottleneck.

## Arithmetic and accuracy

The old Q8.24 exponential clipped inputs on the pretrained checkpoint. The new [processing element](../../hardware/qwen_fixed/README.md) uses signed Q32.32 linear values, explicit signs and zero flags, and 18 fractional bits in base-two log space. It adds the log magnitudes and expands once per term. Two 512-row tables and shift-add interpolation implement log and exponential. Interpolation still computes a small product by adding shifted terms. “Zero DSP” describes the mapped circuit. It does not imply free arithmetic or exclusive use of the atomic EML operator.

The [integer reference](../../experiments/eml_lm_scaling/qwen_integer.cc) chooses the fractional bits for each signed 64-bit dot accumulator from the two rows' largest log magnitudes. For width d and their sum P in real log units, F is 59 − ceil(log₂ d) − floor(P), clamped to [0, 62]. Magnitudes round half up. The CPU rejects unsafe reductions. RMSNorm puts the sum of squares and d times epsilon on the same scale and halves a log difference for the inverse root. Softmax subtracts the maximum and SiLU uses a nonpositive exponential argument. The Qwen head dimension is 64, so score scaling uses a three-bit shift.

The [driver](../../experiments/eml_lm_scaling/qwen_integer.py) covers input normalization, grouped-query attention, RoPE, residuals, SwiGLU, output normalization and tied vocabulary projection. It converts the local BF16 checkpoint, biases and positional tables on the host. It verifies the checkpoint hash before use. The reference is the dense float64 implementation with identical weights. All 24 blocks run with integer arithmetic. In a separate control only block 21 uses that arithmetic.

| Probe | Packed nodes | Decisions matched | Largest logit difference with block 21 only | Largest with all blocks |
|---|---:|---:|---:|---:|
| Smoke | 4 | 2/2 | 0.000195 | 0.000167 |
| Fresh questions | 160 | 8/8 | 0.000178 | 0.001489 |
| Previous questions | 224 | 16/16 | 0.000170 | 0.000846 |
| Repeated prose | 410 | 1/1 | 0.000121 | 0.000240 |
| Four continuations through EOS | 103 | 28/28 | 0.000283 | 0.001031 |

The five runs raised no overflow faults. Small products can still round to zero, including 103 nonzero terms on the eight fresh questions. The maximum logit differences stayed below half the smallest top-two margin within each run. These 55 choices include correlated prefixes and mistakes. The model still gave 12 for the question where 14 marbles remain. The 410-token probe measures numerical stability on one completion. It cannot establish long-context retrieval or reasoning ability.

**Causality control.** The original packed-tree experiment masks attention probabilities, but a masked value can affect the precision chosen for the probability–value dot. We preserve this experiment with `packed_scale=True`. The default instead gathers only visible keys and values before computing each row. A regression test puts a huge masked value beside a three-unit raw value and requires the small value to survive. The [isolated cache check](../../experiments/eml_lm_scaling/qwen_cached_integer.py) generates from the integer model's own choices. It compares each step to Hugging Face on that same history. All four answers reached EOS and all 28 choices matched both the live reference and the original continuation IDs. The largest logit difference was 0.001010. This rerun checks the same 28 decisions, so it adds no new questions to the 55 above.

## RTL checks

CXXRTL independently replayed 70 layer-21 dots from the fresh prompts, including a peak and a final-query example for each of seven projections and both attention products in each of fourteen heads. Every raw 64-bit result matched. These fixtures stress the new model on fresh inputs, separate from the [historical clipping examples](QWEN_EQUIVALENCE.md).

The [single-stream simulator](../../hardware/qwen_stream/executor.cpp) drives Verilated logic from a host scheduler. The host supplies instructions, addresses, masks, comparisons, signs, positional coefficients, buffer storage and KV-cache management. Auxiliary combinational outputs are sampled by the host. The [driver](../../experiments/eml_lm_scaling/qwen_rtl.py) compares all block outputs, cached keys and values, and all vocabulary logits to the integer implementation. It uses the original packed arithmetic for this replay. Cycle counts exclude host scheduling, memory delivery and conversion overhead.

On the four-token prompt `2+3=`, the arithmetic stream generated `5` followed by a comma, matching both dense choices. The comma is the checkpoint's continuation. A second run performed only attention in RTL with strictly visible inputs and used integer software elsewhere. All 48 layer hashes and both full vocabulary hashes matched the first run. This rules out a masked-scale discrepancy on this example alone.

| Host-scheduled Verilator step | Dot terms | Arithmetic cycles | Faults | Maximum difference from dense logits |
|---|---:|---:|---:|---:|
| Four-token prefill | 1,568,129,024 | 2,089,504,696 | 0 | 0.00024243 |
| One cached decode | 494,176,256 | 995,268,952 | 0 | 0.00026878 |

**The biggest remaining cost on this trace is repeated weight conversion.** The single stream encodes each projection weight on each invocation. The cached step used 501,092,696 cycles beyond its dot terms. Of those, 493,961,216 issues encode fixed projection and vocabulary weights (24 × 896 × (896 + 128 + 128 + 896 + 3 × 4,864) + 151,936 × 896). Moving fixed weights into compact storage once would remove that repeated LOG work. The parallel bank below tests this approach on a tile only. Its performance cannot be applied directly to the whole model.

## Feeding parallel lanes

We replayed 128 rows of the layer-21 down projection on one actual activation vector, including the peak row 62. Each pass contains 622,592 terms. The [RTL bank](../../hardware/qwen_stream/bank.sv) charges a credit counter for every weight plus seven scale bits per row. It assumes an on-chip broadcast of activations, precomputed scale metadata and an always-ready parallel output sink. It models delivery of whole beats from an ideal link. It does not implement physical memory, bit packing across bus beats or a controller. Each of the 72 runs checked all 128 raw outputs against the integer reference.

The direct transport sends 32 log bits plus sign and zero. The [compact transport](../../experiments/eml_lm_scaling/qwen_compact.py) exploits the checkpoint's BF16 significands. It sends a sign, six bits encoding the leading-one position or zero, and seven more significand bits. A 128-entry ROM recovers the fractional log. Across all 494,032,768 parameters in 290 tensors, five tiny BF16 values rounded to zero upon Q32.32 conversion. Compact encoding then changed zero signed-log values. This guarantee concerns the converted checkpoint. More precise weights may require another format.

**Useful terms per simulated clock** include pipeline drain. One term contributes one signed product to a reduction. Columns give sustained weight-link bytes per clock.

| Lanes | Direct 64 B | Compact 16 B | Compact 64 B | Compact 128 B | Compact 256 B | Compact 512 B | Compact unlimited |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| 4 | 4.00 | 4.00 | 4.00 | 4.00 | 4.00 | 4.00 | 4.00 |
| 16 | 15.06 | 9.14 | 16.00 | 16.00 | 16.00 | 16.00 | 16.00 |
| 32 | 15.06 | 9.14 | 31.99 | 31.99 | 31.99 | 31.99 | 31.99 |
| 64 | 15.06 | 9.14 | 36.56 | 63.96 | 63.97 | 63.97 | 63.97 |
| 128 | 15.06 | 9.14 | 36.56 | 73.09 | 127.84 | 127.87 | 127.87 |

At 64 B/clock, the direct format plateaued at 16 lanes. The compact format improved the plateau by 2.43×, close to 34/14. Relative to sending ordinary BF16 weights, the payload saving is only 12.5%. A conventional design could also compress weights. This comparison establishes no speed or energy advantage over a GPU. The [legacy array](LANE_ARRAY.md) separately exercises FIFO backpressure and serialized result delivery using different arithmetic.

### Synthesis and next decision

Yosys mapped the full arithmetic stream to 4,868 LUT primitives, 429 flip-flops, two RAMB36E2 and zero DSPs for XCUP. A single dot-only bank including the credit counter used 2,068 LUTs with direct weights and 2,105 with compact weights. Both used 350 flip-flops, one RAMB36E2 and zero DSPs. Four compact lanes mapped to 8,205 LUTs, 1,331 flip-flops, four RAMB36E2 and zero DSPs. The 32-lane compact bank mapped to **65,267 LUTs, 10,487 flip-flops, 32 RAMB36E2 and zero DSPs**. The build checks for multiply, divide, power and multiply-accumulate cells before mapping and DSP blocks afterward. Primitive counts exclude I/O pads. The designs have no measured routing frequency or physical power result.

The [follow-up experiment](QWEN_HBM.md) implements the buffered 32-lane tile with two simulated AXI read ports and a finite output drain. Compare against a conventional fixed-point multiply-accumulate tile under the same timing and precision constraints. Measure post-route clock, sustained bytes per cycle, errors and energy. A GPU rental would help with training or a matched GPU baseline. It cannot resolve these hardware questions.

### Reproduce locally

Use the repository's Python environment, C++17 with OpenMP, Yosys via YoWASP and Verilator (tested with 5.054). Run from the repository root. The checkpoint directory must contain the pinned model, tokenizer and optional Python dependencies described in [the original runner](../../experiments/eml_lm_scaling/run_qwen_equivalence.sh). The new runner works offline and writes results there. It regenerates the compact ROM in the source tree.

```bash
bash experiments/eml_lm_scaling/run_qwen_integer.sh /tmp/eml-qwen all
.venv/bin/python -m experiments.eml_lm_scaling.qwen_evidence /tmp/eml-qwen > /tmp/qwen_fixed.json
```

For shorter checks, run the stages `integer`, `bank` and `rtl` separately. The bank uses the integer stage's `unseen.dots`. The full RTL replay can take tens of minutes on a CPU. Host runtimes depend on concurrent workloads.
