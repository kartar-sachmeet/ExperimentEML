# From a working calculation to a useful chip

Decision record, 16 December 2026

The calculators can now agree on the tested answers. The next question is how fast the chip can feed them. With a simulated delivery rate of 64 bytes per clock, 32 compact calculators reached 88% of the peak. Doubling to 64 helped a little. Doubling again made no difference. [See the experiments and limits](QWEN_FIXED.md).

The [two-port HBM simulation](QWEN_HBM.md) now includes burst transfers, real double buffers, backpressure and activation preloads. At ideal delivery the wide tile sustained 24.98 terms per clock including preload. The [offline weight format](QWEN_PREPACKED.md) removes repeated fixed-weight log conversion.

## What survived testing

- [Attention](ATTENTION_PARITY.md) recovered the original example's 14.6% gap. That number described one output coordinate. Legacy checkpoints keep their original behavior.
- [Matched training](EQUIVALENCE.md) produced identical predictions across 16,704 primary positions. Both small models failed the paired reasoning and retrieval tests. There is no demonstrated general reasoning or million-token retrieval result for the native EML model.
- [Pretrained Qwen](QWEN_EQUIVALENCE.md) preserved all 16 first tokens and all 28 greedy decisions on four longer answers, including errors. Ten first tokens were correct. The 494M-parameter run used five CPU threads. Signed-log arithmetic handled matrix products with separate sign and zero logic. Only selected primitives ran as atomic EML circuits.
- The [projection sample](qwen_equivalence.json) clipped three of 169 peaks. Scales chosen after observing this batch removed clipping on that sample. [Attention and normalization](qwen_attention_range.json) need separate solutions. Even after masking, 79 of 336 head/layer combinations exceeded the Q8.24 magnitude limit of 128. RMSNorm sums of squares reached about three million.
- CPU forward times were 1.74 s dense and 106.52 s signed-log with instrumentation and overlapping work. These are batch timings. FPGA time to first token, sustained tokens/s, energy per token and cost per token are unknown.

## Which lanes exist?

| Design | Parallel lanes | Evidence |
|---|---:|---|
| Qwen projection term check | 1 simulated | [CXXRTL driver](../../experiments/eml_lm_scaling/equivalence_lane.cc) replayed sampled exponentials. No full-model FPGA run. |
| Fused exponential lane | 1 | [ECP5 route](../../hardware/eml_training/fused_lse_unit/fused_lse_ecp5_route.json) estimated 47.22 MHz and missed 100 MHz. [VU47P route](../../experiments/aws_f2_results/vu47p_v2_and_b1_b2_collated_metrics.json) reports 250 MHz and zero DSPs. |
| General EML cores | 4 and 12 | [VU47P build results](../../experiments/aws_f2_results/vu47p_v2_and_b1_b2_collated_metrics.json) include trapfree45_n4 and three clusters of four lanes. |
| General Champion | 16 | [Vivado report](../../experiments/aws_f2_results/champion_n16/vu47p_postroute_metrics.json) estimates 237.98 MHz, missing the 250 MHz target. Its 16 interleaved contexts per lane give 256 streams. |
| Qwen dot banks | 1, 4, 16, 32, 64, 128 | [Verilator tile runs](QWEN_FIXED.md) use direct or compact weights. The single-stream simulator handles complete blocks separately. |
| Larger general arrays | Estimates only | [Capacity study](../../hardware/eml_fpga/FINAL_FPGA_DEBATE_AND_SCALABILITY_REPORT.md) discusses 226–318 general lanes. The older 364 fused-lane estimate uses different resource assumptions. Neither is a routed Qwen array. |

No locally attached physical FPGA was detected at the last check. Remote runtime status was not checked. Routing estimates, software simulations and board measurements answer different questions. The projected 15–19× graphics advantage also awaits physical comparison. See [renderer measurements](../EML_BENCHMARKS.md).

## Where to spend effort

1. **Reduce memory traffic.** The [activation reuse experiment](QWEN_REUSE.md) removed redundant vector loads and established a conventional control. The [four-position EML bank](QWEN_TILE.md) now shares the weight stream. The [queued 64-lane bank](QWEN_WIDE.md) saved 43.97% of prompt projection cycles with ideal responses. [Shorter transfers](QWEN_FAST.md) saved 7.19% of ideal decode cycles, with slight regressions in irregular single-position tests. Measure sustained bandwidth on real traces and test reduced weight traffic before widening again. Keep the DSP control separate from the multiplier-free design.
2. **Check timing and cost.** Compare routed clock rates, resource use and throughput under the same precision and bandwidth. The 32-lane choice depends on the assumed link.
3. **Verify full-system inference.** Move the remaining host control and data movement into a deployable design. Run the benchmark below when physical testing resumes. Until then, keep training rentals and ASIC spending on hold.
4. **Test portability.** The [toy V4.1 study](V41_DEEPSEEK_EML.md) checks routing, compressed attention and causal decoding. A pretrained checkpoint needs a separate translation and range audit.

### Benchmark contract

Keep weights resident and report loading separately. Use the same checkpoint, tokenizer, prompt IDs, batch size one and greedy policy. Test 128, 512 and 2,048 input tokens. Record actual output length, warmup, run count and clock. Report median and p95 request-to-first-token latency. For N > 1, decode rate is (N − 1) divided by seconds from first to last token. Measure memory traffic, stall cycles, wall power and joules per output token with the same system boundary. Report simulation cycles and board measurements separately.

### DeepSeek options and arithmetic budgets

[DeepSeek-R1-Distill-Qwen-1.5B](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B/blob/main/config.json) uses Qwen2 with 28 layers, 12 heads and an untied output projection. The [pinned R1 replay](DEEPSEEK_R1.md) checked all 28 layers in software and replayed projections for two positions through a 32-lane RTL tile. The [follow-up HBM replay](R1_HBM.md) covers all prompt positions and cached decoding with the stream arithmetic RTL under host control. [Local inference timings](R1_BENCHMARK.md) measure software separately.

At 128 input tokens the simple dense causal estimate is 168.65 billion terms for prefill and 1.55 billion for the next token. With hidden size H, KV width K, feed-forward size F and L layers, projection terms per token are P = L(2H² + 2HK + 3HF). Add one vocabulary projection V×H, plus causal attention. Prefill costs TP + VH + LH T(T+1), and cached decode costs P + VH + 2LH(T+1). Streaming the matrix weights once per output at two bytes each gives about 3.09 GB before KV traffic.

The earlier 1,024-lane, 250 MHz example gives an ideal 0.659 s prefill floor and 164.7 tokens/s decode ceiling at one term per cycle. Neither the array nor these rates have been demonstrated. The 2,048–8,192 lane scenarios were hypothetical.

[DeepSeek V4.1 Flash 1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214) is a separate architecture. Its [configuration](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/blob/main/config.json) includes 40 text layers, 384 routed experts with six selected, compressed attention, FP4 experts and a 1,048,576-token limit. The [8B input / 16B output active-parameter figures](https://deepseek.com/en/news/deepseek-v4-1-flash/) are workload clues. Treating 16B as one term per active parameter gives 16 tokens/s for the same hypothetical array before attention, routing and bandwidth costs. Start with one expert and a routing trace. Pretrained V4.1 translation remains open.
