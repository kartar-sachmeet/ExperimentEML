# What happens when I say hi?

Two different models can use EML. The first learned its weights in this project. The second learned its weights at Qwen and uses our integer arithmetic to run them. Their answers below are greedy generations from the actual local checkpoints. Each prompt starts a new conversation.

| You | Model | Reply |
|---|---|---|
| hi | Our 100M EML assistant | The universal EML operator is eml(x, y) = exp(x) - ln(y), which forms a complete single-gate continuous basis withithout hardware multipliers. |
| hi | Qwen2.5-0.5B-Instruct on EML | Hello! How can I assist you today? |

The typo in the first reply is original. The [native assistant training set](../../experiments/eml_lm_scaling/assistant_and_100m_campaign.py) contains a near-identical answer to a question about the EML operator. The model retrieved a familiar pattern on the wrong occasion. We have no evidence that a hardware change would fix this. The Qwen prompt and all ten generated token IDs including EOS matched the standard model. The [saved record](eml_chat.json) includes both outputs.

## Try it locally

From the repository root, use the project virtual environment. The native checkpoint lives under `experiments/eml_lm_scaling/results_campaign3_100m_assistant`. The second command uses the [prepacked image](QWEN_PREPACKED.md) and the local tokenizer library. Omit `hi` for a prompt loop. Type `/quit` to exit.

```bash
.venv/bin/python -m experiments.eml_lm_scaling.eml_chat hi
PYTHONPATH=/tmp/eml-qwen/lib .venv/bin/python -m experiments.eml_lm_scaling.eml_chat --image /tmp/eml-prepacked hi
```

## What is the advantage?

**Software training.** Think of a child practicing from a workbook. In [one experiment](../paper/EML_ZERO_MULTIPLIER_SILICON_AND_SCALING_PAPER.md), our 100M model made better next-byte predictions after the same 1,048,576 training bytes. Average loss was 2.1991 versus 2.3351 nats per byte for the scaled dense recipe. Lower is better. Changing the dense learning rate reversed the result at some smaller sizes. The [longer 100M comparison](LM_LEVERAGE.md) favored the conventional model with different data splits. So we have a win against one recipe and no general claim of superior learning. In [matched training](EQUIVALENCE.md), the mathematically equivalent implementations agreed on 16,704 predictions and the expanded EML implementation took about 10.6 times as much CPU time.

**Hardware and software together.** Our calculator can use different parts to reach the same answers. The mapped RTL can avoid dedicated DSP multipliers, leaving them available for other work. [Training simulations](../paper/EML_ZERO_MULTIPLIER_SILICON_AND_SCALING_PAPER.md) checked updates and memory contents. [Prepacked inference](QWEN_HBM.md) avoids recomputing fixed weights and uses 14-bit fields instead of 16-bit BF16 words, a 12.5% weight payload reduction before headers. These are specific resource advantages. Lookup tables, memories, shifts and additions still have a cost. There is no demonstrated training cost, training speed, energy or general accuracy win over a tuned GPU system.

**CPU inference.** The native decoder previously clamped the same trained weight pairs and computed two exponentials and their difference every byte. The [chat command](../../experiments/eml_lm_scaling/eml_chat.py) now prepares that difference once and still uses PyTorch for the projection. This inference-only optimization is also available to other implementations. The [benchmark](../../experiments/eml_lm_scaling/eml_chat_bench.py) warms each implementation, alternates order across four pairs with three CPU threads, and requires identical outputs and confidence summaries. For the complete reply to `hi`, the median time fell from 27.19 seconds to 7.94 seconds, a **3.42× speedup against our own original CPU decoder**. One-time preparation took 0.16 seconds, excluded from both medians along with checkpoint loading. The output was identical, including its mistaken subject. This is a single prompt on a busy machine. The recorded single runs occurred under varying contention. Use the paired benchmark for comparisons.

```bash
OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 taskset -c 2,4,6 .venv/bin/python -m experiments.eml_lm_scaling.eml_chat_bench
```
