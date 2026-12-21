# DeepSeek-R1-Distill-Qwen-1.5B on EML

Follow-up experiments cover [HBM and stream arithmetic RTL](R1_HBM.md) and [CPU and Radeon inference costs](R1_BENCHMARK.md). The direct tile measurements below describe the earlier experiment.

**The pretrained model kept all 1,113 greedy choices in the signed-log CPU comparison.** The fixed-point and RTL experiments covered shorter sequences. Matching a model's decisions also preserves its mistakes.

| Local comparison | Greedy choices matched | Largest absolute logit gap |
|---|---:|---:|
| Dense vs signed-log, six short completions | 12/12 | 1.23 × 10⁻¹² |
| Dense vs signed-log, three chats | 1,101/1,101 | 1.52 × 10⁻¹¹ |
| Dense vs integer, six short completions | 12/12 | 0.000641 |
| Integer vs RTL-assisted, one short completion | 2/2 | 0 |

The Hugging Face cached baseline, unpadded Hugging Face replay, dense implementation and signed-log implementation picked identical tokens. The largest HF vs dense gap was 5.85 × 10⁻⁵. The smallest dense top-two logit margin in chat was 0.00188. Across all 28 layer outputs at the scored positions, the largest dense vs signed-log absolute gap was 9.02 × 10⁻¹¹. Dense vs integer reached 0.00362 on the short suite.

### Answer quality

| Chat task | Observed answer | Generated tokens including EOS when present |
|---|---|---:|
| 17 + 25 | 42 | 281 |
| Python `print(sum(range(4)))` | Stated 6, explanation cut off | 512 |
| Three bags of four marbles plus two | 14 | 308 |

All three stated the correct result. Only two reached EOS. The first pilot stopped all three at 128 tokens. The longer reference preserved those prefixes exactly. The six raw completions asked for two variants each of addition, Python and a two-operation expression. Four began with the expected digit. Both Python completions continued the code with `>>> print`. These nine examples test translation on selected prompts. They cannot establish general reasoning ability or benchmark accuracy.

### Hardware scope

One nonzero parameter rounded to zero during conversion to Q32.32. The 14-bit encoding exactly represents the rounded values. On the two selected positions, 394 projection calls covered 1,594,112 checked rows and 3,087,138,816 product terms. All matched the CPU reference. The simulator counted 96,475,452 tile cycles, which equals the product count divided by 32 lanes plus six cycles per call. The two logits tensors and all saved per-layer states matched the separate integer run bit for bit. The [earlier zero-DSP mapping](QWEN_FAST.md) applies to the projection arithmetic. This run uses a direct testbench connection to that tile.

The long CPU signed-log replay took about 1,800 seconds for 1.88 trillion product terms on this host. This includes prefix replay. It is unsuitable for estimating hardware throughput or interactive generation speed.

## What ran

The [official checkpoint](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B/tree/ad9f0ae0864d7fbcd1cd905e3c6c5b069cc8b562) has 1,777,088,000 BF16 parameters. The architecture is a dense Qwen2 causal LM with 28 layers, 12 query heads and two KV heads. It has separate embeddings and output weights. This experiment does not cover the full DeepSeek mixture of experts or MLA. No training or remote model code was used.

1. **Conventional reference.** Hugging Face Transformers 4.57.3 eager mode generated tokens greedily with a KV cache, explicit positions and left padding. We used float64 weights for numerical comparison. Some library operations use float32 internally. Padded queries attend only to themselves to keep softmax finite. An initial run with nonfinite logits was rejected. We checked every decision again on unpadded sequences without a cache. The chat template supplies the beginning of the reasoning section. Generation stops at EOS or 512 new tokens. Short raw completions have a two-token cap.
2. **Signed-log CPU.** The [adapter](../../experiments/eml_lm_scaling/deepseek_r1.py) feeds all reference prefixes into a causal prefix tree. We compare custom float64 dense and signed-log implementations at every decision. Large matrices are processed in groups of 32 input rows to bound the working set. They share input tokens, masks and rotary coefficients. The latter evaluates projection and attention products with log addition, exponentiation and sign handling. Host floating-point operations include reductions and attention scaling. Matching every greedy decision implies the same trajectory on these inputs.
3. **Fixed-point CPU.** A checked table converts BF16 weights through Q32.32 to 14-bit codes in 16-bit containers. The model holds expanded logarithms and signs in host memory. Embedding lookup, biases and RMS weights use direct Q32.32 conversion. All 196 decoder projections and the vocabulary head use the translated weights. The attention scale uses a quantized reciprocal square root of 128. RoPE uses base 10,000. The six short prompts run independently with their own generated tokens and KV caches.
4. **RTL arithmetic.** The [Verilator wrapper](../../hardware/qwen_hbm/r1_tile.cpp) replays the final position of `2+3=` and a cached continuation through the 32-lane EML tile. Every projection row is checked against integer CPU arithmetic before the result feeds the next operation. Earlier prompt positions, activation encoding, scale selection, output rescaling, attention, normalization, nonlinearities, cache and control stay on the host. The cycle count includes reset and drain per projection with inputs always ready. It excludes HBM and host latency. No board, timing, power or real tokens/s measurement was made.

## Reproduce locally

Use the repository Python environment with CPU PyTorch, Transformers 4.57.3, tokenizers and safetensors. Install Verilator, a C++17 compiler and OpenMP. Run from the repository root with a scratch directory on a filesystem that permits shared libraries.

```bash
set -eu
d=/tmp/eml-r1
mkdir -p "$d"
rev=ad9f0ae0864d7fbcd1cd905e3c6c5b069cc8b562
for f in config.json tokenizer.json tokenizer_config.json generation_config.json model.safetensors; do
  curl --fail --location --retry 3 -o "$d/$f" "https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B/resolve/$rev/$f"
done
hardware/qwen_hbm/r1_tile.sh "$d"
export HF_HUB_OFFLINE=1
for mode in float integer rtl chat; do
  .venv/bin/python -m experiments.eml_lm_scaling.deepseek_r1 "$d" "$mode"
done
.venv/bin/python -m experiments.eml_lm_scaling.r1_evidence "$d" > "$d/deepseek_r1.json"
R1_TILE="$d/tile.so" .venv/bin/python -m pytest -q tests/test_deepseek_r1.py
```

The [collector](../../experiments/eml_lm_scaling/r1_evidence.py) checks shapes, prompt hashes, workload counts and exact integer tensors. Its separate numerical acceptance function checks decision agreement and the floating-point tolerances. Tests use the [archived report](deepseek_r1.json). The weights and scratch arrays stay outside Git.
