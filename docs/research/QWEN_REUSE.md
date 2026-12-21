# Activation reuse and a conventional 32-lane comparison

**Keeping one input vector in the existing bank saved 17.22% of cached decode cycles.** Both arithmetic designs benefit. On this workload the cycle counts differ by only 0.06%. The useful distinction is which FPGA resources they consume and the numerical precision they deliver.

## What changed

A projection can have many more output rows than the bank handles in a command. The vocabulary head alone needs 1,187 commands. All of them read the same input. The [bank](../../hardware/qwen_hbm/hbm_bank.sv) now keeps both the vector and its peak between commands. The head loads 896 words once, down from 1,063,552 words.

The controller presents a 32-bit tag at start. Set `reuse=0` after a full preload, or set `reuse=1` in IDLE with the previous successful tag and width and no new writes. The first write invalidates the entry. A fault requires reset. A tag identifies the vector by agreement with the controller. The bank cannot detect a caller that gives different data the same tag. The simulator compares every word before reusing a vector between projections. Its comparison and input encoding run on the host and are outside the cycle totals.

On a one-token decode the projections for query, key and value share one vector. The gate and up projections share another. Each layer now needs three 896-word vectors and one 4,864-word vector. Including the final head, that is 97 loads totaling 182,144 words, down from 3,859,072. A policy limited to one load per projection would use 246,656 words. During prefill, four different input positions cycle through each projection, so a single retained vector cannot capture that extra sharing.

## Replay on the pretrained 494M Qwen checkpoint

| Bank measurement | Four-token prefill | One cached decode |
|---|---:|---:|
| Commands | 10,691 | 3,563 |
| Weight bytes including headers | 2,748,495,360 | 866,256,384 |
| [Previous EML cycles](QWEN_HBM.md) | 67,415,011 | 21,355,747 |
| EML cycles with reuse | 56,153,315 | 17,678,819 |
| Conventional MAC cycles with reuse | 56,185,388 | 17,689,508 |
| EML cycle reduction | 16.71% | 17.22% |

The test uses ideal AXI responses, counts one cycle per accepted activation word and one per start, and includes the full transfer and result drain. Both use the same two 256-bit read ports, 14-bit weight image, 34-bit activation interface, 32 lanes, signed 64-bit accumulators and Q32.32 outputs. The MAC pipeline adds three clocks per command. A difference of just over 0.06% in achieved clock frequency could reverse the decode ranking.

The prompt was `2+3=`. Both paths selected `5` and then a comma. Every static projection goes through RTL, including the tied head. For each design the host checks 1,824,512 output rows and 48 layer hashes plus both logits hashes against its own integer reference. The [MAC reference](../../experiments/eml_lm_scaling/qwen_mac_reference.cc) uses the original checkpoint, full Q32.32 weights, independent peak scans and 128-bit products. The host supplies embeddings, dynamic attention, cache management, normalization, residuals, nonlinearities and RoPE. Two matching decisions establish a regression check only.

## Arithmetic and resources

The [MAC lanes](../../hardware/qwen_hbm/mac_bank.sv) multiply a truncated 26-bit normalized activation significand by an eight-bit weight significand. Each magnitude exponent is the bit length of its absolute Q32.32 integer. With fractional precision F, the product shifts left by ea + ew + F − 98 bits. A negative shift rounds the magnitude to nearest with ties away from zero. The sign is applied separately. F uses the sum of the two floor-log peaks and the same width-dependent guard budget as EML. EML uses signed Q18 logs and exponential lookup. The interface widths match, while the numerical precision and encoding costs differ.

| Layer 21 fixture against float64 from Q32.32 inputs | EML | Conventional MAC |
|---|---:|---:|
| Relative L2 error | 1.89e-6 | 1.67e-8 |
| Maximum absolute error | 0.00306 | 0.0000277 |

These 3,584 distinct rows cover two activations each for query and down projections. The four traffic patterns repeat those rows. The relative error ratio applies only to these fixtures.

The full model shows a much smaller difference. The maximum absolute logit errors against the dense reference were 0.000242 and 0.000269 for EML prefill and decode, versus 0.000208 and 0.000242 for MAC. Both paths still share the host integer operations.

| Native Yosys 0.69 XCUP mapping | EML | Conventional MAC |
|---|---:|---:|
| DSP48E2 | 0 | 32 |
| LUT1–LUT6 total | 70,263 | 52,119 |
| Flip-flops | 16,281 | 20,256 |
| RAMB36E2 | 37 | 5 |
| URAM288 | 8 | 8 |

EML saves 32 DSPs and 3,975 flip-flops at a cost of 18,144 additional LUTs and 32 additional block RAMs. These are mapped cell counts before placement and routing. Both runs emitted memory port resizing warnings. The simulations exercise source RTL. Post-mapping equivalence and physical resource packing remain unverified.

For this bank, the conventional design is the stronger starting point when DSPs are available and LUTs or block RAMs constrain replication. Keep EML as the DSP-free alternative. Each position in this run still streams the transformer weights separately. The [follow-up EML experiment](QWEN_TILE.md) reuses those weights across four positions.

## Transfer controls

| 28-command sweep | EML reload | EML reuse | MAC reload | MAC reuse |
|---|---:|---:|---:|---:|
| Ideal | 419,734 | 350,614 | 419,818 | 350,698 |
| Variable latency | 621,011 | 551,891 | 621,095 | 551,975 |
| Slow second port | 1,109,807 | 1,040,687 | 1,109,891 | 1,040,771 |
| Blocked sink | 432,942 | 363,822 | 433,158 | 364,038 |

Reload and reuse transfer traces match within each design once preload is excluded. The 69,120 cycles saved per sweep come from 24 avoided loads. The blocked sink responds to output validity, so its absolute stall schedule differs across pipelines. Use the first three rows to isolate arithmetic latency.

Both widths reject reuse after reset, a changed width, a changed tag, a partial overwrite and a missing preload without reuse. Each design also passed the original 14 address, preload and response fault cases. Directed MAC tests cover bubbles, rounding at both stages, sign, zero, product overflow, accumulator overflow, final conversion overflow and sticky fault reset.

## Reproduce locally

Use the [prepacked image](QWEN_PREPACKED.md), original checkpoint with `unseen.dots`, Verilator, a C++20 compiler and native Yosys 0.69 with read_slang. The [comparison script](../../hardware/qwen_hbm/compare.sh) keeps generated model data outside the repository. The [saved evidence](qwen_reuse.json) can be tested without rebuilding.

```bash
hardware/qwen_hbm/compare.sh /tmp/eml-qwen /tmp/eml-prepacked /tmp/qwen-bank-comparison
.venv/bin/python -m pytest -q tests/test_qwen_{mac,reuse,hbm}.py
```

For later routed comparisons use the same [Vivado flow](../../hardware/qwen_hbm/timing/signoff.tcl) with QWEN_MAC set to 0 or 1. The Tcl branches were exercised with mock commands only. Neither design has a measured board clock, power, latency or tokens per second.
