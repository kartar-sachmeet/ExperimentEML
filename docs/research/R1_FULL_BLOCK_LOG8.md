# Track B S3 · Full decoder blocks with Log8-Q14

**Keep a precision option for attention before committing to a homogeneous one-byte block.** Projection-only fidelity did not predict full-block quality on these four openings. Against BF16, single-byte full Log8 added 0.46265 nats/token on DeepSeek, 0.07692 on SmolLM2 and 0.81817 on Pythia. Matched full INT8 had lower loss on DeepSeek and Pythia. SmolLM2 favored Log8. Neither single-byte design met the <0.02 target on any checkpoint.

## Where precision mattered

- **DeepSeek** lost 0.50774 [+0.32734, +0.68815] when attention moved into Log8. Centering keys with one byte almost recovered the loss (+0.02135 vs BF16). Of the four Q/K correction placements, the minimum passing change was one extra Log8 byte for K alone and a second QK dot. Q alone left +0.43467. K alone gave −0.00728 [−0.02171, +0.00716]. Adding the Q correction as well gave +0.00139. K alone minus correcting both was −0.00866 [−0.03829, +0.02097]. Choose K alone for cost on this evidence. The interval does not establish a loss advantage over correcting both.
- **SmolLM2** already lost 0.06096 at the projection rung, consistent with the larger [projection study](R1_Q14_MULTI_MODEL.md). The attention increment was +0.01552 [−0.00255, +0.03360]. Restricting residual writes to eight fractional bits cost +0.02074 [+0.01495, +0.02653] relative to full. Only the two-byte guard design passed by point estimate (+0.01780). Its upper endpoint of +0.02001 leaves the strict threshold unresolved.
- **Pythia** lost 0.87290 [+0.81219, +0.93361] at the attention step. Correcting Q and K recovered 0.78239 relative to full. Delaying gamma rounding alongside that correction left a +0.07211 gap. Centering alone cut the gap to +0.05246. The two-byte guard alone left +0.04008. Combining the latter two changes reached +0.00115 [+0.00031, +0.00199] with 98.63% top-1 agreement.

These are the smallest passing choices **among the tested configurations** by operand byte count and then number of PE passes. The study does not establish a global bit minimum. It did not search intermediate code widths, every placement of extra bytes, or every residual width. The K correction and centering controls leave the softmax temperature and ROM unchanged, so the large recoveries do not require a larger exp2 table. They do not rule out interactions with other errors. The two-byte results are a fallback design for the same PE. They cannot qualify a one-byte weight store.

## Ablation ladder

The first six rows are cumulative. The next row is the matched full INT8 baseline. Remaining rows change the full Log8 design. Agreement compares top-1 predictions against BF16. Accuracy compares them against the true next token. PPL is exp(pooled NLL). Each linked JSON gives unrounded metrics, absolute intervals and paired differences for **all four metrics**, including successive ladder steps and comparisons to BF16. Agreement and accuracy use fractions in JSON.

These are exploratory paired measurements on 512 targets per checkpoint. Use the tables to select a design for validation. With only two openings per domain there are just nine possible document-count combinations in the stratified bootstrap. The 10,000 draws (NumPy seed 20261219) resample documents with replacement within domain, sharing indices across modes. Each interval uses the 2.5th and 97.5th percentiles. PPL differences subtract exponentiated pooled losses on each draw. Intervals are pointwise and do not account for testing several designs on the same data.

On the shared local CPU the four-document DeepSeek norm rung took 204 seconds and the guard control took 441 seconds. We stopped at the paired subset. A 64-document rerun with the chosen design and an independent holdout are still needed. The runner’s functions were evaluated in stages with separate caches and baseline predictions retained for agreement checks. Source hashes identify the consolidated reproducer.

### [DeepSeek](R1_FULL_BLOCK_LOG8_FULL.json)

| Mode | NLL | PPL | Agreement % | Accuracy % | Δ NLL vs BF16 [95% CI] |
|---|---:|---:|---:|---:|---:|
| BF16 | 4.891385 | 133.1378 | 100.00 | 28.12 | 0 |
| Log8-Q14 | 4.895237 | 133.6517 | 90.23 | 28.32 | +0.00385 [+0.00128, +0.00642] |
| norm | 4.882929 | 132.0167 | 86.33 | 27.73 | -0.00846 [-0.04229, +0.02538] |
| attention | 5.390673 | 219.3509 | 60.55 | 23.83 | +0.49929 [+0.28505, +0.71352] |
| mlp | 5.403427 | 222.1664 | 59.18 | 24.41 | +0.51204 [+0.30463, +0.71946] |
| full | 5.354035 | 211.4597 | 58.98 | 23.63 | +0.46265 [+0.31734, +0.60796] |
| INT8-full | 4.981083 | 145.6320 | 71.29 | 26.56 | +0.08970 [+0.04817, +0.13122] |
| res8 | 5.262476 | 192.9587 | 62.11 | 25.20 | +0.37109 [+0.20176, +0.54043] |
| wide | 5.355167 | 211.6993 | 62.70 | 23.63 | +0.46378 [+0.31376, +0.61380] |
| qk2 | 4.892771 | 133.3226 | 87.30 | 27.34 | +0.00139 [-0.04268, +0.04545] |
| guard | 4.885302 | 132.3305 | 95.31 | 27.93 | -0.00608 [-0.01026, -0.00190] |
| center8 | 4.912734 | 136.0107 | 87.89 | 27.73 | +0.02135 [+0.00081, +0.04188] |
| q2 | 5.326055 | 205.6252 | 59.57 | 24.61 | +0.43467 [+0.31349, +0.55585] |
| k2 | 4.884109 | 132.1727 | 87.70 | 27.73 | -0.00728 [-0.02171, +0.00716] |

### [SmolLM2](R1_FULL_BLOCK_LOG8_SMOLLM2.json)

| Mode | NLL | PPL | Agreement % | Accuracy % | Δ NLL vs BF16 [95% CI] |
|---|---:|---:|---:|---:|---:|
| BF16 | 3.127274 | 22.8117 | 100.00 | 42.58 | 0 |
| Log8-Q14 | 3.188230 | 24.2455 | 84.96 | 42.38 | +0.06096 [+0.03894, +0.08297] |
| norm | 3.208856 | 24.7508 | 83.98 | 41.21 | +0.08158 [+0.06373, +0.09944] |
| attention | 3.224381 | 25.1380 | 84.18 | 40.43 | +0.09711 [+0.06737, +0.12685] |
| mlp | 3.225639 | 25.1697 | 82.42 | 40.62 | +0.09836 [+0.07158, +0.12515] |
| full | 3.204192 | 24.6356 | 84.57 | 40.82 | +0.07692 [+0.05335, +0.10048] |
| INT8-full | 3.284096 | 26.6849 | 79.30 | 40.82 | +0.15682 [+0.14092, +0.17273] |
| res8 | 3.224930 | 25.1518 | 82.03 | 40.82 | +0.09766 [+0.07935, +0.11596] |
| wide | 3.196565 | 24.4484 | 85.94 | 41.41 | +0.06929 [+0.06619, +0.07239] |
| qk2 | 3.199006 | 24.5082 | 82.81 | 40.82 | +0.07173 [+0.04335, +0.10012] |
| guard | 3.145075 | 23.2214 | 96.68 | 42.19 | +0.01780 [+0.01559, +0.02001] |
| center8 | 3.201005 | 24.5572 | 83.59 | 40.62 | +0.07373 [+0.05716, +0.09030] |

### [Pythia](R1_FULL_BLOCK_LOG8_PYTHIA.json)

| Mode | NLL | PPL | Agreement % | Accuracy % | Δ NLL vs BF16 [95% CI] |
|---|---:|---:|---:|---:|---:|
| BF16 | 3.657317 | 38.7572 | 100.00 | 35.16 | 0 |
| Log8-Q14 | 3.675096 | 39.4524 | 89.26 | 35.74 | +0.01778 [+0.00483, +0.03073] |
| norm | 3.691843 | 40.1187 | 87.30 | 35.74 | +0.03453 [+0.02603, +0.04302] |
| attention | 4.564741 | 96.0377 | 51.17 | 26.17 | +0.90742 [+0.85520, +0.95964] |
| mlp | 4.436082 | 84.4434 | 52.34 | 27.34 | +0.77877 [+0.71717, +0.84036] |
| full | 4.475488 | 87.8375 | 46.88 | 25.98 | +0.81817 [+0.77354, +0.86280] |
| INT8-full | 3.793166 | 44.3967 | 77.15 | 33.59 | +0.13585 [+0.06841, +0.20328] |
| res8 | 4.446207 | 85.3028 | 51.17 | 24.41 | +0.78889 [+0.68551, +0.89227] |
| wide | 4.515346 | 91.4092 | 51.17 | 25.39 | +0.85803 [+0.79582, +0.92023] |
| qk2 | 3.693097 | 40.1690 | 80.86 | 34.57 | +0.03578 [+0.02724, +0.04432] |
| guard | 3.697398 | 40.3422 | 83.79 | 34.18 | +0.04008 [+0.02255, +0.05761] |
| center8 | 3.709777 | 40.8447 | 83.59 | 35.35 | +0.05246 [+0.03382, +0.07109] |
| wide-qk2 | 3.729426 | 41.6552 | 80.08 | 33.79 | +0.07211 [+0.05399, +0.09023] |
| center | 3.658468 | 38.8019 | 98.63 | 35.16 | +0.00115 [+0.00031, +0.00199] |

## Measurement boundary

This is an empirical CPU arithmetic study. The existing signed Q14 projection kernel has [PE comparisons](R1_Q14_MODEL.md). The new block composition is a proposed datapath. No block RTL, timing, resource, generation or power claim follows from these scores.

Each model gets WikiText starts 1 and 32 and the first two Python openings from the [pinned study](R1_LOG_EXPANDED.md), in one four-document batch. Each context resets at BOS and scores 128 next-token targets. The runner checks all 64 token hashes against that checkpoint’s original report before selecting indices 0, 1, 48 and 49. The subset overweights Python compared with the 48/16 split. The checkpoints share texts but use different tokenizers. Compare rungs within each checkpoint.

The [runner](../../experiments/eml_lm_scaling/r1_full_block_log8.py) uses the same BF16-source FP32 reference and projection-only code as [Decision 1A](R1_Q14_MULTI_MODEL.md), including Pythia’s one BF16 rounding. It checks that every linear module ran once, including the vocabulary head. SmolLM2 ties the head to the embedding weights. Pythia has a fused QKV projection, partial RoPE, parallel residual branches, LayerNorm and GELU. DeepSeek and SmolLM2 use grouped-query attention, serial residuals, RMSNorm and SwiGLU.

The first three additions retain FP32 projection output scaling, bias and residuals. Each newly enabled unit converts its inputs to fixed point. Norms and nonlinearities supply codes and a row peak to the next PE directly. The full rung also moves embedding values, projection drains, biases and residuals to fixed point. Weight packing, coefficient generation (including a RoPE position table), and embedding conversion are offline work. Only after the last drain are logits converted to FP32 for scoring. INT8-full shares these boundaries, ROMs, variance and log-domain nonlinearities, with signed INT8 operands for projections, QK, PV and gamma multiplication.

## Arithmetic contract

- Signed linear registers use int64 with 20 fractional bits. Log registers carry 18 fractional bits. The CPU uses int64 intermediates except for the existing int32 log encoder and PE sums. The shifts, products and sums follow PyTorch integer semantics, including wrap on overflow. These are reference widths. Range reduction for a specific device needs a separate overflow audit.
- Offline conversion rounds to nearest even. [Qwen’s integer encoder](../../experiments/eml_lm_scaling/qwen_integer.cc) normalizes magnitudes by leading bit and interpolates the 512-entry log ROM. Zero uses a sentinel. The inverse takes bits 17:9 of the fractional log and forms 32768 + bits 29:15 of [exp36.hex](../../hardware/qwen_hbm/exp36.hex), as in [r1_log8_drain](../../hardware/r1_f2/log8/core.sv). Multiply a signed Q14 sum by this factor and shift by floor(log peak) + 20 − 29, rounding magnitude ties up. The original drain uses 32 fractional output bits. Direct exp2 uses the same factor without the Q14 divisor.
- Activations use a per-vector maximum log. Round 1 + 8 times the distance in octaves to nearest even, clamp to 1…127, add the sign bit and zero values more than 16.75 octaves down. INT8 activations use the same peak, exp2 of the relative log, round magnitude ties up and clamp to −128…127. Weight bytes follow the existing offline encoders. [pe.sv](../../hardware/r1_local/pe.sv) semantics apply to both attention dots and every projection.
- LayerNorm subtracts the nearest integer mean (ties toward positive infinity). RMSNorm skips centering. Right shift to at most 25 magnitude bits, round ties away, sum squares, floor the mean and add epsilon shifted into the same units. Restore the shift after halving the variance log. Subtract this RMS log from the combined input and gamma peak. XOR signs and add the two seven-bit code distances with a carry before rebasing. LayerNorm reconstructs the product for beta addition and re-encodes. The wide control instead sums unrounded Q18 logs before output encoding.
- Rotate Q/K with Q20 sine and cosine, rounding ties toward positive infinity. Fold −½ log₂(head width) into each QK drain. Causal softmax subtracts the legal maximum, multiplies by 378194 / 2¹⁸ (log₂ e), rounds to Q18, sums Q20 exp2 values and subtracts the log of this sum. Masked entries are zero. Add each token’s V peak to its log probability before encoding P. That makes the V scale causal even though the PE reduces over time. The qk2 control encodes the remainder after reconstructing Q and K, then adds two more drained PE products, ΔQ Kᵀ and Q ΔKᵀ. It omits ΔQ ΔKᵀ.
- For SwiGLU, with t = x log₂ e, use min(t,0) − log₂(1 + exp₂(−|t|)) for log sigmoid, flooring the linear term at −64. Add the gate and up magnitude logs and XOR signs. GELU adds a precomputed Q18 log₂ Φ(x) from 8,193 entries spanning ±8 in 1/512 steps, with endpoint clamping. Both emit DOWN bytes directly. The res8 control rounds embeddings and every residual write to eight fractional bits (ties toward positive infinity), holding drains at Q20.

### Precision controls and cost

The **q2** and **k2** controls retain just the corresponding cross term from qk2. **wide-qk2** enables both delayed gamma rounding and qk2. These controls keep a single byte per projection operand. A second K byte also increases KV cache storage. A second Q byte can be transient.

**guard** uses the wide norm and reconstructs the MLP output in Q20. Each projection and attention product uses three PE dots. For inputs A and B the three terms are A₀B₀, ΔA B₀ and A₀ ΔB. Each Δ is the original Q20 value minus the reconstruction of the first byte, encoded again with a new peak. Add the separately drained results in Q20. For PV the probability operand includes the corresponding V peak, so the V correction re-encodes P with the correction peak. This needs two bytes per stored weight plus scales and triples dot work. It retains the Log8 arithmetic unit and gives up single-byte operand storage. **center** applies guard after subtracting the first rotated key from all keys in each head. This changes quantization while preserving real softmax probabilities and causality.

**center8** applies the same subtraction to ordinary full Log8. It needs a fixed-point reference key per KV head, captured after RoPE at the start of each sequence, and one subtraction per new key component. It leaves PE dot count and stored token byte width unchanged.

## Reproduce locally

Use the pinned directories and corpus prerequisites in [Decision 1A](R1_Q14_MULTI_MODEL.md). The runner reads local files only. Pass `--pairs 0` for the 64-document extension or `--residual 8 10 12 14 16 18` for additional fractional widths.

```bash
export PYTHONPATH=/tmp/r1-timing.DRR1XM/lib HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=""
export OMP_WAIT_POLICY=PASSIVE OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1
export MALLOC_ARENA_MAX=2 TOKENIZERS_PARALLELISM=false
runner=experiments.eml_lm_scaling.r1_full_block_log8
.venv/bin/python -m "$runner" /tmp/r1-timing.DRR1XM/model FULL /tmp/deepseek.json
.venv/bin/python -m "$runner" /tmp/q14multi/SmolLM2-360M SMOLLM2 /tmp/smol.json
.venv/bin/python -m "$runner" /tmp/q14multi/pythia-410m PYTHIA /tmp/pythia.json
.venv/bin/python -m pytest -q tests/test_r1_full_block_log8.py
```
