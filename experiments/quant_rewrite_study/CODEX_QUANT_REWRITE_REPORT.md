# When a cheaper rewrite costs accuracy

**Decision — keep the identity candidate and validate on shifted inputs.** A positive error weight can reject harmful rewrites, but a calibration winner can still fail badly. On a token-zero spike, the frozen Center8 choice reached **78.12% relative error** against **12.71%** for identity and **6.42%** for mean centering. These are synthetic output errors, not model accuracy losses.

## Scalar counterexamples

The five templates come from the two rulebooks selected by [verified_rewrites.py](../../eml/verified_rewrites.py). The learned rules run in reverse. The study counts distinct EML gates per standalone DAG. It evaluates exp(a) − ln(b) in float64 on positive log arguments and independently rounds inputs and each gate output across pairs of scalar probes. A singleton would represent its own peak exactly. Each rule has 512 pairs. Both exact-arithmetic expressions are checked numerically against each other at rtol 1e-11 and atol 1e-12. This study did not rerun Lean.

| Rule | Gates | Depth | Mean absolute error before → after | Worse / better lanes |
|---|---|---|---|---|
| law_9 | 5 → 1 | 5 → 1 | 0.05734 → 0.01672 | 131 / 581 |
| law_17 | 6 → 6 | 6 → 5 | 0.14837 → 0.14757 | 10 / 10 |
| law_32 | 6 → 6 | 6 → 6 | 2.91410 → 2.94852 | 13 / 7 |
| proposed_law_23 | 8 → 7 | 8 → 6 | 15.17164 → 16.98652 | 197 / 193 |
| proposed_law_43 | 8 → 6 | 8 → 6 | 0.02462 → 0.02462 | 0 / 0 |

For law_9, row 390 lane 1 has x = [0.70296012, 0.82486731], y = [1.10484952, 1.60249575] (rounded here). The long form matches 1.81001575, while the short form gives 1.87597313. Row 21 lane 0 instead cuts error from 0.241419 to zero. Even mean error worsens for proposed_law_23. Gate minimization alone cannot enforce accuracy. Within this score, γ must be positive to penalize errors and large enough to change the decision.

Counts treat changes within 1e-12 × max(1, |reference|) as ties. Inputs use bounded rule-specific intervals in scalar_inputs because nested exponentials overflow on broader probes. The counts describe these intervals only. The reference is always the initial expression. Full precision witnesses include both lanes in [the results](codex_quant_study.json).

## Vector search and transfer

Each case uses 64 pairs of 32 × 32 matrices. The table shows relative Frobenius error (%) over the batch against unmodified float64 output. Only operands are rounded after transformation. Dot products, preprocessing and stable softmax use float64. The independent codec follows [R1 encode](../eml_lm_scaling/r1_q14_model.py) with row peaks, signed magnitude codes 1–127, step 1/8 octave and strict flush below 2^-16.75 of peak. No Q14 accumulator is simulated.

| Keys | Identity | Center8 | Mean | Median | Winner at γ = 100 |
|---|---:|---:|---:|---:|---|
| Shared +8 | 11.456 | 1.323 | 1.095 | 1.095 | Center8 |
| Uniform | 1.107 | 1.323 | 1.097 | 1.093 | Identity |
| +16 in one channel | 1.116 | 1.323 | 1.095 | 1.095 | Identity |
| Paired queries, shared +8 | 11.456 | 1.296 | 1.064 | 1.064 | Center8 |
| Same pairs, token zero +64 | 12.707 | 78.116 | 6.417 | 6.144 | Mean |

Subtracting any common key vector adds a row constant to logits. The spike control pairs opposite query coordinates so the added constant vector at token zero has zero exact dot product. The two final rows use identical draws. Center8 spreads the spike across all other keys, degrading resolution. This deliberately constructed stress case makes no claim about real sink frequency. A single peaked channel also fails to justify Center8.

| Matmul inputs | Identity | SmoothLog8 | Winner at γ = 100 |
|---|---:|---:|---|
| First X channel ×32 | 2.430 | 0.646 | SmoothLog8 |
| Uniform | 3.372 | 3.411 | Identity |
| Last X channel ×32 | 2.482 | 2.518 | Identity |

Draws are uniform on [-1,1] before shifts, with queries divided by √32. The diagonal s = √(max|X| / max|W|) per channel is fitted on peaked calibration only. (X/s)(W·s)ᵀ preserves the product. Uniform and moved-channel rows reuse that scale. Reversion to identity requires scoring on those inputs.

At (α, β, γ, δ) = (1, 1, 100, 0.1), freezing the peaked winners incurs excess held-out cost **70.665** on the spike and **0.271** on the moved channel against the best available candidate on each shifted batch. These comparisons are retrospective. There is no automatic drift detector.

## Cost assumptions and reproduction

C = αG/32768 + βD/6 + γ‖error‖₂/‖reference‖₂ + δE/(32768 × 1.5319). G counts scalar MACs and preprocessing operations per example. D counts a multiply and five balanced reduction levels plus preprocessing. Common softmax and encoding costs are omitted. Pure (1,1,0,0) selects identity everywhere. With (1,1,500,0.1) mean wins on shared +8. At γ = 2000 median wins on the spike. The JSON retains all five weight settings, costs and nondominated candidates.

| Operation | Extra gates | Extra depth | Extra pJ |
|---|---:|---:|---:|
| Center8 subtraction | 1024 | 1 | 1568.6656 |
| Mean reduction, scale and subtraction | 2048 | 7 | 3137.3312 |
| Median via 15 bitonic layers, midpoint and subtraction | 8768 | 18 | 13431.6992 |
| Smooth both operands in parallel | 2048 | 1 | 3137.3312 |

**ANALYTICAL_HARDWARE_MODEL.** [docs/research/R2_4WAY_POST_ROUTE_SILICON.json](../../docs/research/R2_4WAY_POST_ROUTE_SILICON.json) reports tile16_r2_log8 at 1.5319 pJ/MAC zero-delay, 2.545 approximate glitch and 3.6243 SDF. The model charges the zero-delay rate for every operation, including one compare-exchange or EML gate. Energy is therefore proportional to gates and cannot independently validate δ. The proxy excludes data movement, scale fitting and possible offline weight folding. No preprocessing or transcendental energy was measured.

**EMPIRICAL_SYNTHETIC_FLOAT64.** From the repository root run the following. Seed 251226 generates calibration and single-channel controls, +1 uniform and +2 shifted cases and the paired control.

```sh
uv run --no-project --with numpy python experiments/quant_rewrite_study/codex_study.py
uv run --no-project --with numpy --with mpmath --with pytest pytest -q tests/test_codex_quant_study.py
```
