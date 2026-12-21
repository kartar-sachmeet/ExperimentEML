# Closing the attention gap in EML-LM

For a fixed head with the same projected queries, keys, values and additive bias,
the target is

```
softmax(Q Kᵀ / √d + bias) V
```

The original LogMuP attention replaces each input with
φ(x) = 2 sinh(tanh(x/2)) and rounds 1/√d to a power of two.
For q = [1,0,0,0], K = [3q,0], V = [q,0] and zero bias, both scales equal
1/2. The first probability changes from about 0.818 to 0.729 and the
first value from 1 to about 0.957. Both changes affect the output.
A constant correction factor would fail on other inputs.

| First coordinate | CPU result |
|---|---:|
| Legacy LogMuP | 0.6980795135389343 |
| Explicit formula | 0.8175744761936437 |
| LogMuP_ExactAttention_LM | 0.8175744761936437 |
| Atomic EML circuit, midpoint rounded to float64 | 0.8175744761936437 |

The 14.6158% shortfall is relative to the explicit answer on this example.
Claude independently reproduced the discrepancy and identified the same
feature transform and separate scaling issue.

## How the circuit implements it

The new training path uses PyTorch scaled dot-product attention, including
the model's existing distance bias. The independent circuit in
`eml/transformer.py` uses the existing total real arithmetic operations.
Write x = P(x) − N(x) with P(x) = exp(x) and N(x) = exp(x) − x ≥ 1.
Expand each product of two differences into four signed products.
Each positive product u v is exp(log(u) + log(v)). This recovers raw
signed products even at zero. The circuit divides each dot product by
√d, adds finite bias, skips masked keys, then computes softmax and
the weighted sum. A fully masked row returns zeros.

## Reproduce locally

```sh
.venv/bin/python -m experiments.eml_lm_scaling.attention_parity
OMP_NUM_THREADS=1 .venv/bin/python -m pytest -q tests/test_exact_attention.py tests/test_cached_decode.py
```

[CPU measurements](attention_parity.json) separate the two checks.

* The first circuit used 1,573 distinct gates. A second signed rectangular
  example with head width 3, bias and masking used 2,320 gates and agreed
  with PyTorch within 2.8e-17. The reported radii enclose circuit evaluations
  before conversion to float64. Tests also compare both heads from an
  initialized model against the input to its output projection.
* Across eight head widths, PyTorch float64 forward and Q/K/V gradient
  errors against the explicit formula were below 8e-15. Training uses
  PyTorch autograd. The circuit check covers forward evaluation only.

Select `--architectures LogMuP_ExactAttention_LM` in `run_scaling_sweep`.
Strict state loading distinguishes this model from legacy checkpoints.
The older adaptive reasoning runs and silicon estimates still describe the
old models. Removing the bound on attention inputs requires fresh range,
cancellation and fixed-point checks before hardware claims.

The [prior single-seed attention substitution](PARALLEL_MEMORY.md) already
tested standard attention in a separate training experiment. At learning
rate 0.008 validation loss went from 3.1688 to 3.1427 nats per byte.
Projections, normalization, feed-forward layers and readout still differ
from the Transformer control. To measure the effect on reasoning, retrain
with matched seeds, data order and tuning budgets, then score held-out
chain depths and wording with the same stopping and shortcut controls.
