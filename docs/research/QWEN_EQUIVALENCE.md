# Does pretrained Qwen preserve its answers under signed-log arithmetic?

**Yes on these prompts. The existing fixed-point design fails the range check.** This is a local inference test using [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775) (Apache-2.0). The scripts verify the pinned safetensors SHA-256. The same 494,032,768 parameters serve all three paths. No training or distillation took place.

## A and B. Modern baseline and arithmetic

The Hugging Face Transformers 4.57.3 eager implementation serves as the external control. A separate float64 implementation runs all 24 blocks with RMSNorm, rotary embeddings, 14 query heads sharing two KV heads, query/key/value biases, residuals, SwiGLU and a tied output head. Reference calls use separate prompts. The two custom paths share a prefix tree with per-node positions, and each node can see only its ancestors and itself.

For finite nonzero scalars the product magnitude is exp(log |x| + log |w|). Sign is handled separately. The CPU kernel encodes zeros with a sentinel low enough for exp to underflow to zero. It replaces projection and attention matrix products with signed exponentials and sums. The tensor path also uses signed-log products for scaling, rotation and gating, with ordinary reductions, scalar constants and precomputed trigonometric coefficients. This implementation requires sign handling and control logic. It is distinct from the native LogMuP model and from an all-gate execution of Qwen.

A separate 1,832-gate atomic EML circuit evaluated four-element RMSNorm, RoPE rotation with fixed coefficients, and SiLU gating. Maximum absolute error against float64 was 1.12e-16 or less on these inputs. The [earlier atomic replay](EQUIVALENCE.md) covers projections, residuals and scaled attention in a small model. No finite test proves unrestricted numerical equivalence.

## C. Pretrained behavior

[Primary comparison](qwen_equivalence.json) covers 16 prompts in eight pairs. The premise changes in each pair. The first predicted token was identical across all three paths on all 16 prompts. Ten first tokens matched the expected digit. Addition, subtraction, multiplication and division each passed both versions. The story and comparison each passed one. Neither two-operation arithmetic nor chain traversal passed either version in this first-token test. Exact first-token scoring can penalize an answer that starts with an explanation.

[Greedy continuation comparison](qwen_sequences.json) covers four additional questions. The reference generated with a KV cache. Both custom paths scored every reference prefix. Identical argmax at every prefix implies identical greedy continuation by induction. All 28 decisions matched through EOS. We extended the initial six-token cap to 32 after one truncation.

| Prompt summary | All three outputs | Expected |
|---|---|---|
| 17 + 25 | 42 | 42 |
| 17 + 35 | 52 | 52 |
| Three bags of six, give away four | 12 | 14 |
| Three bags of six, give away six | 3 x 6 - 6 = 18 - 6 = 12 | 12 |

The final number is correct in three cases. Two follow the number-only instruction and give the right answer. The same mistake on the third question is evidence of preservation too. These hand-written probes address behavior on a single checkpoint. They cannot establish general reasoning, long-context performance or fidelity under sampling.

The maximum dense versus signed-log logit difference was 9.40e-13 across both suites. The maximum difference relative to Hugging Face was 2.80e-5. The [reference code](https://github.com/huggingface/transformers/blob/v4.57.3/src/transformers/models/qwen2/modeling_qwen2.py) uses float32 in RMSNorm and softmax even with double weights.

## F. Arithmetic and hardware

The first-token batch packed 514 input tokens into 224 distinct prefix nodes. Its 841 matrix calls consumed 84,489,273,344 exponential terms and 580,335,616 log input slots. These include masked pairs computed before masking and exclude elementwise work. A four-exponential expansion of every matrix product would require four times as many term slots. This is an arithmetic count, not a latency estimate.

Matrix inputs and outputs count 5.38 GB at float64 with one access per element per call. Writing logs adds 4.64 GB. Reading both log values and both sign sources afresh for every term gives 2.70 TB of logical inner-loop reads before reuse. These are accounting scenarios, not measured DRAM transactions. Storing every parameter in 34 bits for Q10.22 plus sign and zero flags would take 2.10 GB versus 0.99 GB for BF16. The CPU runs took 1.74 s dense and 106.52 s signed-log. The latter includes range capture and overlapped a separate sequence job. No deployment speed ratio follows from this timing.

CXXRTL simulated the existing mode-2 exponential lane on 64 random products and the maximum magnitude product for each of 169 projections. Peak selection finds the largest weight and activation magnitude per input channel and takes the maximum of their products. Three peaks saturated, in zero-based feed-forward down projections 2, 3 and 21. The largest was 1,081.33. Post hoc shifts of 4, 4 and 5 bits brought all samples into range, with maximum absolute error 6.31e-5 or less. One nonzero term rounded to zero. A fixed five-bit shift on all down projections also prevented clipping but zeroed five terms. The scales came from this same batch. Only term exponentiation ran through the lane. Sign, logarithms, scaling and accumulation remained in software.

[Separate dense range replay](qwen_attention_range.json) found further problems. Of 336 layer/head combinations, 84 exceed the Q8.24 magnitude limit of 128 in query-key products before masking. Even excluding masked pairs, 79 exceed it. The largest live product was 6,755.62. Probability-value products stayed below 10. A seven-bit shift would fit the observed individual query-key products. That alone does not protect the remaining operations.

| Unscaled quantity | Peak magnitude |
|---|---:|
| RoPE product | 219.53 |
| SwiGLU output | 1,817.01 |
| Query-key sum before masking | 13,914.22 |
| Attention score after division by eight | 1,739.28 |
| RMSNorm squared input | 2,926,972.36 |
| RMSNorm sum of squares | 3,004,807.19 |

These peaks identify where using one common unscaled output format would fail. They do not assert all stages already use that format. Next, test shared power-of-two scales per head and projection, normalize RMSNorm inputs before squaring with corresponding epsilon adjustment, and size accumulators separately. Freeze scales on calibration data and test unseen prompts through a bit-accurate full block before assigning any FPGA throughput or energy gain.

## Reproduce

From the repository root run `bash experiments/eml_lm_scaling/run_qwen_equivalence.sh` with the existing Python environment, uv, g++, curl and Yosys tools. Downloads use a temporary directory and the scripts regenerate the JSON reports. The main experiment used the same stages with partial overlap. Run `.venv/bin/python -m pytest -q tests/test_qwen_equivalence.py` for local checks without downloading the weights. Claude independently reviewed the arithmetic, range calculations and greedy comparison through HC, including recomputing the projection peaks.
