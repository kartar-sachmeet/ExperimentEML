# What EML has demonstrated

## Rendering

The [RTX 4090 run](../experiments/runpod_results/rtx-1080p/exp3_continuous_rtx_tiled_summary.json) casts rays through a scene of 32 Gaussian primitives. The renderer selects up to five per ray. For the same 256 × 256 view, switching from FP64 to FP32 with native special functions cut elapsed time from 402.53 ms to 49.01 ms, **8.21× faster**. The images agreed to 108.17 dB PSNR. The benchmark used CUDA despite the legacy Vulkan field name.

The [full HD result](../experiments/runpod_results/rtx-1080p/exp3_rtx_1080p_32gaussians.ppm) took 1.362 seconds per frame, about 0.73 frames per second. The timer includes candidate selection, packing, GPU execution and readback. It excludes file encoding. The precision comparison applies only to the smaller view. There is no matched conventional renderer or dedicated RT-core baseline here.

Selecting five primitives reduced the circuit from 104,368 to 18,346 gates per ray. On the separate 64 × 64 test it took **411.91 ms vs 258.17 ms** for the full scene, with mean absolute error 0.0186. Measure repeated warmed runs, image error against all primitives, and identical end-to-end work against a conventional Gaussian renderer before claiming a competitive speedup. See the [timing audit](../experiments/debate_10usd/post_runpod_codex_audit.json).

## Other benefits and their limits

| Workload | Recorded result | Scope |
| --- | --- | --- |
| [Panoramic vision](../experiments/jepa_2_0/PHOTO_AND_FPGA.md) | Mean matching error fell from 73.73° to 65.81° on 24 held-out photos after changing the EML training recipe. | The 0.58° lead over dense retrieval was inconclusive. The paired interval ran from −1.26° to +2.42°. |
| [Robot planning](../experiments/runpod_results/jepa-mpc-v2/exp2_jepa_stochastic_mpc_v2_summary.json) | All 50 simulated runs reached the goal without collision across five conditions. | The suites reused ten seeds. The reported 7.47–7.76 ms measures two GPU rollouts within the controller. |
| [Quantum simulation](../EML-based%20Products/eml-integrators/README.md) | At a step size of 0.25, the EML-5S integrator reduced error about 8.8× relative to Suzuki-4 on an eight-qubit Ising model. | Both schemes use five stages. The result measures accuracy at that step size. |
| [Quaternion arithmetic](../EML-based%20Products/eml-fast-bilinear/benchmark_results.json) | The quaternion product uses eight multiplications instead of sixteen. | Extra additions and data movement affect elapsed time. |
| [Arithmetic hardware](../hardware/eml_training/fused_lse_unit/cxxrtl_fused_lse_report.json) | 212,992 simulated cycles vs an estimated 9,043,968 for atomic EML operations, a 42.46× ratio. | One layer and an internal reference. |

## Hardware readiness

The [Vivado report](../experiments/aws_f2_results/vu47p_v2_and_b1_b2_collated_metrics.json) separates the designs. The small three-region shell passed routing at the 250 MHz target with +0.064 ns setup slack. The integrated B1+B2 trainer missed it by 4.698 ns, with estimated maximum frequency 114.97 MHz. Both report zero DSP48E2 blocks. A shell passing timing does not establish throughput for a full trainer.

The [readback test](../hardware/eml_training/integrated_b1_b2/README.md) checks all 4,194,304 words over 16 simulated steps. Next, resolve trainer timing or lower its clock, integrate the board shell and host controller, and compare physical readback with the same oracle. Record total energy, elapsed time and validation loss together. The earlier 4.9× ASIC energy estimate compares modeled joules at a fixed workload. An equal-quality energy advantage remains unmeasured.

## Campaign IV CPU pilot

At 25,056 parameters the choice of training recipe changed the ranking. With [the older default recipes](../experiments/eml_lm_scaling/results_campaign4_pilot/default.json), mean validation loss at 131,072 bytes was 3.517 for the μP Transformer and 3.002 for EML. Switching to the standard Transformer and independently selecting fixed rates gave the following [paired results](../experiments/eml_lm_scaling/results_campaign4_pilot/matched.json). Lower loss is better.

| Training bytes | Standard Transformer | EML with ShiftAdamW |
| ---: | ---: | ---: |
| 16,384 | 3.519 | 3.472 |
| 65,536 | 2.826 | 2.923 |
| 131,072 | 2.681 | 2.748 |

The Transformer finished ahead on all three seeds. The mean loss gap was 0.067 nats per byte (2.50%). Mean CPU training times were 1.38 and 3.38 seconds respectively, excluding tuning and validation. Timings are illustrative because other local tests ran concurrently. The comparison changes several training choices together and cannot isolate an architectural cause.

We evaluated nine fixed rates per arm from 2⁻¹¹ through 2⁻³ on model seed 101 and stream seed 79. The [dense grid](../experiments/eml_lm_scaling/results_campaign4_pilot/dense_lr_grid.json) selected 1/32. The [EML grid](../experiments/eml_lm_scaling/results_campaign4_pilot/eml_lr_grid.json) selected 1/8, the highest rate tested. The standard Transformer uses gradient clipping at 1.0. The shift optimizer follows its existing unclipped path. Paired runs use seeds 7, 31 and 59, stream seed 73, batches of 16, a 128-byte context and 16,384 validation bytes per checkpoint. Both arms verify the same packed corpus and split hashes. Selection and reporting use the validation split, leaving the test split untouched.

Run from the repository root with a new output directory.

```bash
.venv/bin/python -m experiments.eml_lm_scaling.campaign4_pilot --output-dir /tmp/eml-c4
```

The pinned corpus has 58,222 training windows, sufficient for this pilot. Repeating the [Campaign III 100M comparison](../experiments/eml_lm_scaling/results_campaign3_100m_assistant/b3_scaling_summary.json) requires a larger corpus packed once for all runs. Verify its hash, retune both arms, repeat on identical GPUs and report a sealed test score. Compare measured joules at the first common loss target. If either arm misses the target, report that outcome without extrapolating a speedup.

## Four times the training budget

The [longer CPU run](../experiments/eml_lm_scaling/results_campaign4_horizon/) reproduced each pilot loss before the first learning-rate change. All three seeds used the same byte windows across all four conditions. We kept the original starting rates and compared constant rates with halving after 131,072 and 262,144 bytes. Each optimizer kept its per-step weight decay. Values below are mean validation loss in nats per byte.

| Model and schedule | 131,072 | 262,144 | 524,288 |
| --- | ---: | ---: | ---: |
| Transformer, fixed | 2.6814 | 2.5832 | 2.5212 |
| Transformer, halved | 2.6814 | 2.5190 | 2.4257 |
| EML, fixed | 2.7484 | 2.6416 | 2.5692 |
| EML, halved | 2.7484 | 2.6009 | 2.5126 |

Both models improved with halving on every seed. EML improved by 2.2% over its fixed rate and finished 3.6% above the scheduled Transformer. This experiment covers 25,056 parameters and one data order. The effect at 100M remains unknown.

### Does the 100M assistant follow a changed value?

On [24 paired prompts](../experiments/eml_lm_scaling/results_campaign4_horizon/binding_probe.json), we supplied the answer sentence up to the first digit. Each pair changes only the requested two-digit number, adding 42 to keep both values in the held-out split. Each of eight names appears in each of three positions. Greedy decoding of the next two bytes got 5/48 values right, both values right in 1/24 pairs, and gave unchanged predictions in 10/24 pairs. This probes the saved fine-tuned checkpoint under a supplied prefix. It cannot distinguish data, optimizer and architecture effects. A useful next comparison is to fine-tune both models on the same varied examples and score both members of each pair, including independently generated test templates.

### Reproduction

Run from the repository root. The binding probe requires the local Campaign III assistant weights and checks their hash. The horizon run uses the tracked corpus and pilot results.

```bash
.venv/bin/python -m experiments.eml_lm_scaling.campaign4_horizon --output-dir /tmp/eml-horizon
.venv/bin/python -m experiments.eml_lm_scaling.binding_probe
```

## Radeon rendering trade-off

On a local Radeon NAVI14 using Vulkan, each 64 × 64 comparison on the same 32-Gaussian scene had two warmups and six timed rounds, alternating order. Speedup is the median of paired wall-clock ratios. Error is mean absolute difference in raw RGBA channels against the same precision at a cap of 32 after the initial ray filter.

| FP32 candidate cap | Median render | Paired reference median | Speedup | Mean error |
| --- | ---: | ---: | ---: | ---: |
| [5](../experiments/graphics_results/radeon_64_top5.json) | 48.21 ms | 235.34 ms | 4.92× | 0.018632 |
| [12](../experiments/graphics_results/radeon_64_top12.json) | 94.78 ms | 232.52 ms | 2.46× | 0.001304 |

Twelve candidates reduced error by about 93% relative to five on this view. For comparison, changing only precision at five candidates gave an error of 0.00000154. This suggests varying the candidate count with scene complexity. Confirm on more views and larger images before setting a default. These results do not establish FPGA speed or explain the earlier single RTX 4090 timing.

Run on this host with either candidate count. The [16 × 16 comparison](../experiments/graphics_results/radeon_16_top5.json) also includes CPU references.

```bash
VK_DRIVER_FILES=/usr/share/vulkan/icd.d/radeon_icd.json .venv/bin/python -m experiments.benchmark_exp3_rtx_tiled --size 64 --gpu-only --warmups 2 --top-k 12
```

## Local attention and output experiments

**First priority for scaling: give the EML output layer its own learning rate.** The output layer converts internal features into scores for each next byte. We trained 25,056-parameter models on CPU for 65,536 bytes per run. Four seeds shared one data order, 128-byte context, 4,096 validation bytes, AdamW and gradient clipping. The dense replacements start with the same value and derivative at zero as their EML counterparts. All arms retain EML centering, softplus and the same embeddings at initialization. This isolates choices within the EML model. The dense control differs from the standard Transformer in the longer pilot.

| Projections | Attention | Loss at LR 1/512 | Loss at LR 1/32 |
| --- | --- | ---: | ---: |
| Dense | Standard | 3.1302 | 2.7247 |
| Dense | EML sinh | 3.1351 | 2.7220 |
| EML | Standard | 3.6881 | 2.8697 |
| EML | EML sinh | 3.6894 | 2.8736 |

[Lower rate](../experiments/eml_lm_scaling/ablation_results.json) and [higher rate](../experiments/eml_lm_scaling/factorial_lr32.json) give the same ranking of effects. Changing the attention rule alone moved mean loss by less than 0.005 nats per byte in each comparison. Changing the projections moved it much more.

[Separating output from hidden projections](../experiments/eml_lm_scaling/projection_results.json) at 1/32 with sinh attention gave 2.7203 with only a dense output and 2.9786 with only a dense body. Keeping EML throughout and increasing only the output rate to 1/16 and 1/8 gave 2.7844 and 2.7669. The latter recovered about 70% of the 2.8736 to 2.7220 gap, leaving 0.0449 nats per byte. The optimizer kept the decay per update fixed. These are exploratory validation results, with the highest tested output rate winning. Replicate across more scales and data orders with ShiftAdamW before adopting a default. No 100M weights changed.

### Can a small learned attention module copy values?

The [copy experiment](../experiments/eml_lm_scaling/copy_attention.py) trains a separate 13,384-parameter module on 8,192 synthetic prompts per seed. It ranks every adjacent pair of bytes in the prompt using a learned key from the 12 preceding bytes and a query from the last 32 bytes. Its loss rewards copying the requested two bytes at any matching position. It gets the full user prompt, without a supplied answer sentence. It cannot generate arbitrary answers. This task-specific module has not been connected to the 100M model.

Exact two-byte accuracy averaged across three seeds on the same [evaluation sets](../experiments/eml_lm_scaling/results_copy_attention/). Original uses the 48 previous prompts. Other sets use 120 pairs each, varying only the requested value within each pair.

| Training recipe | Original | Fresh | Six bindings | New wording | New names | Six bindings + new wording + unseen random names |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dense, one template | 100% | 100% | 100% | 92.2% | 61.1% | 27.1% |
| EML, one template | 100% | 100% | 100% | 93.8% | 55.7% | 16.3% |
| EML, varied wording | 100% | 100% | 100% | 93.3% | 62.2% | 18.5% |
| EML, diverse names | 91.0% | 81.7% | 72.5% | 73.9% | 98.6% | 74.2% |
| EML, 25% familiar and 75% random examples | 100% | 100% | 100% | 94.2% | 97.5% | 77.8% |

When the question came before six assignments, the mixed module scored 10.4%. Moving its query window to the last question mark raised accuracy to 91.9% on those same prompts. This is a punctuation heuristic chosen after seeing the failure. Verify on fresh layouts, ambiguous questions and missing values before integrating. A dense control also learned the simple task perfectly, so the result supports explicit copying and more varied examples, without establishing an EML advantage.

## Adaptive GPU rendering

For scenes of exactly 32 Gaussians, the [renderer](../eml-core-rs/eml_core_rs.py) accepts an optional `adaptive_tolerance`. After the existing visibility filter it selects the smallest cap of 5, 12 or 32 that keeps summed omitted optical depth within the threshold. It groups rays by cap, evaluates each group and restores pixel order. Fixed selection remains the default. The threshold controls optical depth and does not guarantee a maximum image error.

[Two views](../experiments/graphics_results/radeon_adaptive.jsonl) of the same 64 × 64 helix on Radeon Vulkan, FP32, one warmup and four timed rounds per view with reversed order on alternate rounds. Each time is median wall time. Errors use the cap-32 frame as reference.

| Method | Time in ms, views 1 / 2 | Mean absolute RGBA error | Maximum absolute channel error |
| --- | ---: | ---: | ---: |
| Fixed 5 | 49 / 48 | 0.01863 / 0.02039 | 0.5175 / 0.5105 |
| Fixed 12 | 98 / 93 | 0.00130 / 0.00156 | 0.1059 / 0.1187 |
| Adaptive 0.01 | 145 / 148 | 0.00057 / 0.00043 | 0.0097 / 0.0093 |
| Fixed 32 | 237 / 231 | 0 / 0 | 0 / 0 |

Use 0.01 for these views when isolated large errors matter. Fixed 12 is faster. Extra dispatch and repacking add overhead, and the adaptive staging buffer currently reserves 32 slots per ray. Benchmark at larger resolutions with bounded memory before drawing conclusions about HD rendering. These measurements use neither a dedicated ray-tracing engine nor FPGA hardware.

### Reproduce locally

Run from the repository root with the project virtual environment active. Use a separate directory for scratch outputs. The projection probe reads the saved 1/32 controls and refreshes its report. Copy checkpoints are ignored by Git.

```bash
python -m experiments.eml_lm_scaling.ablation_factorial --output /tmp/factorial.json
python -m experiments.eml_lm_scaling.ablation_factorial --lr 0.03125 --output /tmp/factorial32.json
python -m experiments.eml_lm_scaling.projection_probe
for seed in 7 31 59; do
  python -m experiments.eml_lm_scaling.copy_attention --seed "$seed" --output-dir /tmp/eml-copy
done
cargo build --release --lib --manifest-path eml-core-rs/Cargo.toml
VK_DRIVER_FILES=/usr/share/vulkan/icd.d/radeon_icd.json python -m experiments.adaptive_rtx
```
