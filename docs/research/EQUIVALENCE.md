# Matched Transformer arithmetic, training and fixed-point replay

[Raw results](equivalence.json) list the conventional model first in each metric pair. These experiments address the existing byte Transformer. Legacy Signed4 and LogMuP have different projection, normalization and activation functions and retain their original checkpoints.

## 1. Component equivalence

The independent tensor implementation uses the same embedding lookup, dimensions, weights and biases as StandardTransformerLM. To express a signed product set P(x) = exp(x), N(x) = exp(x) − x ≥ 1. Then x = P(x) − N(x). Distribute the two differences for xy into four products and compute each positive product as exp(log(a) + log(b)). This identity is exact over reals. The subtractions lose precision as the factors grow.

| Operation | Implementation |
|---|---|
| Embeddings and head layout | Same byte-indexed rows and slices, fixed selections in the circuit |
| Q, K, V, output, feed-forward and vocabulary projections | Sum signed products and add the learned bias |
| LayerNorm | Center by population mean, sum centered squares, add 1e-5 to variance, divide by its square root |
| Position and masking | Subtract log(1 + lag) and omit future keys |
| Attention | Raw scaled dot product, normalized exponentials and signed weighted values |
| Residuals | Add corresponding coordinates |
| GELU | Gaussian CDF series below, with a finite truncation error |

For z = x², exact GELU is x/2 + z exp(−z/2) / √(2π) times the series **on the second term only**, with series 1 + z/3 + z²/(3·5) + … . The first omitted term divided by 1 − z/(2N+3) bounds the discarded contribution for N retained terms when the ratio is below one. This bounds truncation only. Training used 80 terms, with observed absolute preactivations below 3.48. The implementation is unsuitable for arbitrary magnitudes. Independent review found severe cancellation and failures on scaled inputs.

The tensor backend uses PyTorch reduction, scalar arithmetic, logsumexp, autograd and AdamW. The separate atomic EML replay uses the repository's total arithmetic gadgets for the entire selected forward calculation, including the finite series. Byte indices and selected weight rows are inputs. It checks intermediate feed-forward values and two final logits at the last position for bytes [17,29].

| Replay | GELU terms | Atomic gates | Arb bits | Max absolute difference from float64 |
|---|---:|---:|---:|---:|
| Seed 7 initialized, one layer, width 4 | 20 | 24,291 | 1,024 | 1.12e-16 or less |
| Seed 7 trained EML state, two layers, width 16 | 32 | 859,008 | 2,048 | 8.89e-16 or less |

The trained slice's series tail bound was 3.75e-25 per activation. Arb radii apply to the computed finite circuit. Gate count measures the expanded computation graph, not physical area. The underlying mathematical identity does not guarantee equality at every precision or establish a finite exact erf circuit.

## 2. Matched training

Three pairs used seeds 7, 31 and 73. Each model had 12,768 parameters, two heads per layer, width 16, hidden width 32 and two layers. Each pair started from byte-identical parameters. Both optimizers saw the same in-memory batches in lockstep for 240 AdamW updates at 0.003 with weight decay 0.01. Each used 16,320 supervised targets, including 15,360 next bytes from the checked-in B3 corpus, 480 terminal chain digits and 480 recall digits. Training lengths reached 112 bytes. The recorded hashes cover initialization and batch contents.

The maximum training logit, gradient and final parameter differences across seeds were below 1.5e-12, 2e-13 and 7.7e-11 respectively. The summed CPU training times were 8.15 s conventional and 86.46 s expanded. Seeds ran concurrently with one thread each. The expanded path includes range instrumentation and computes only needed last-layer rows for answer-only examples. These are local implementation timings with matched training budgets.

## 3. Held-out behavior

All 16,704 primary predictions agreed. Maximum absolute logit difference was 2.32e-12 or less. Each seed saw the same evaluation examples. Counts below include repeated evaluation across seeds. The score for both members of a pair tests whether changing the relevant fact changes the prediction correctly.

| Test | Correct per implementation | Both members correct |
|---|---:|---:|
| B3 next byte, mean loss 3.323097 nats/byte | 2,599 / 12,288 | n/a |
| One hop, both formats | 112 / 1,200 | 0 / 600 |
| Two hops, both formats | 102 / 1,200 | 0 / 600 |
| Three hops, unseen depth, both formats | 105 / 1,200 | 0 / 600 |
| Recall at 112 bytes | 51 / 600 | 0 / 300 |
| Recall at 512 bytes | 11 / 144 | 0 / 72 |
| Recall at 1,024 bytes | 5 / 72 | 0 / 36 |
| Additional 4,096-byte stress pair with 64 distractors | 1 / 6 | 0 / 3 |

Chain tests use fresh seeds, both training syntax and reversed syntax. Graph uniqueness across splits was not enforced. The primary recall generator places five assignments in lower-case filler. The additional test uses one shared pair with the target digit at index 32. Neither model demonstrated reliable reasoning or long retrieval. The experiment establishes agreement on failures. It provides no 128K or 1M context evidence.

## 4. Hardware verdict

The previous range argument depended on clipped weights and squashed activations. It does not carry over. A fresh CXXRTL build of the existing mode-2 lane receives Q10.22 inputs and returns saturating Q8.24 terms. At x = y = 3 all four terms clip to the same ceiling and the reconstructed product is zero instead of nine.

The alternate split uses P(x) = softplus(x), N(x) = softplus(−x). Their difference is x. Compute log(P) and log(N) before sending pairs to the lane. This costs additional preprocessing. For |x|, |y| ≤ B the maximum term is softplus(B)², so B = 11 fits below 128 in real arithmetic. Near-zero cancellation, quantization and larger inputs still require checks.

| Inputs from trained states | Original saturated terms | Alternate saturated terms | Worst absolute product error, original / alternate |
|---|---:|---:|---:|
| 64 random products per call, 4,032 products | 71 | 0 | 19.02 / 2.20e-6 |
| Original split's peak per call, 63 products | 44 | 0 | 23.96 / 4.89e-6 |

Sampling used the first 32 bytes of four test frames per seed, including intermediate operations computed before masking. Each product needs four exponential terms. On the seed 7 two-byte example, 67,072 product terms went through the simulated lane per variant. Neither clipped on this specific input. The maximum logit differences were 2.38e-5 and 5.29e-6 or less respectively, with both predictions preserved. Preprocessing, recombination, weighted-value mixing and other non-product operations remained float64. No physical throughput, energy, memory traffic or end-to-end fixed-point gain has been established. The original mapping fails the range check. The alternate mapping merits validation before any hardware commitment.

Three independent Claude reviews through HC rechecked the paired metrics and numerical sensitivity, the lane saturation witness, and the trained checkpoint logits.

## Reproduction

From the repository root with the existing Python environment, C++ compiler and Yosys tools, run the following. Intermediate states are stored under /tmp/eml-matched-7ec114d. Timings vary.

```bash
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for seed in 7 31 73; do
    .venv/bin/python -m experiments.eml_lm_scaling.equivalence_run "$seed"
    .venv/bin/python -m experiments.eml_lm_scaling.equivalence_eval "$seed"
    .venv/bin/python -m experiments.eml_lm_scaling.equivalence_eval "$seed" --extended
done
bash experiments/eml_lm_scaling/equivalence_lane.sh .venv/bin/python -m experiments.eml_lm_scaling.equivalence_report
.venv/bin/python -m pytest -q tests/test_equivalence.py
```
