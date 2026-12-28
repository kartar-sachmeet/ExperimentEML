# Wave and bilinear kill tests

28 December 2026 · Track 5 · Local CPU · $0 · [Machine-readable evidence](WAVE_AND_BILINEAR_KILLTEST.json)

| Decision | Evidence |
|---|---|
| **STOP_WAVE_DIRECTION2** | Learned spectral W2 averaged 2.42459. Equal-byte low rank averaged 2.42365 and won two seeds. Equal-product low rank averaged 2.32788 and INT4 averaged 1.96816. Both won every seed. The +0.45643 gap to INT4 exceeds the +0.030 stop threshold. |
| **CONDITIONAL_SOFTWARE_ONLY for the hybrids (narrowed from PASS_D3)** | At 100,064 parameters W4 and Hybrid beat matched **positive-only** real decay by 0.12024 and 0.08991 nats respectively, each on 3/3 seeds, clearing dense NLL, B0-relative direct scope retention, ≥40% memory reduction and INT8 stability gates in Cartesian software simulation (`sheet_conversions = 0`, no wave silicon justified per [Wave Direction §6](WAVE_DIRECTION.md)). Pure W3 failed all 768 direct scope pairs. **Round 2 audit caveats:** `Real4` and `RealHybrid` already clear every `B0`-relative competitive bar without complex phase; `Hybrid` **lost** to `RealHybrid` by `-8.98 pp` on direct scope reversal (`602/768` vs `671/768`); and allowing signed real eigenvalues (`±r`, 0 extra params/bytes/FLOPs) closed `50–90%` of the NLL gap on seed 101 (leaving `-0.015` to `-0.062` nats). |
| **Multi-hop retrieval remains unsolved** | W4 got **0/1,536** two- and three-hop pairs right, Hybrid **1/1,536**, B0 **13/1,536**. A pass relative to this weak control provides no evidence of reliable chaining. |
| **PARK_REFERENCE_LIBRARY** | All 13 counts are matched or bettered by known constructions. No C99 timing win. The BN254 workload measured 1.038× proving speedup against the 1.10× gate. |

The conditional software-only pass supports further software testing of the hybrids on this budget, specifically against signed-real (`±r`) controls. It provides no basis for a wave chip or a multi-hop claim. In the requested one-in-three hybrid, real decay actually solved more direct reversals (671/768 vs 602/768, `-8.98 pp` regression for `Hybrid`). The advantage of phase came solely from language loss, and most of that margin disappears once negative real decays (`±r`) are allowed (see [Round 2 Gemini Audit](AUDIT_R2_TRACK5_GEMINI.md)).

## What was tested

[Wave Direction §§5–6](WAVE_DIRECTION.md) sets the thresholds. The earlier R3-2 static complex matrix experiment lost 0.118 nats at equal width. Here W2 learns a shared input basis, while W3 and the hybrids rotate **temporal state**. All neural results are `SIMULATED_FLOAT`. No cloud, silicon, compiler rewrite or larger-model run was made.

The [runner](../../experiments/wave_killtest/run.py) verifies the Campaign IV file SHA-256 and all three ordered byte hashes in the manifest of `b3_corpus_ctx128.npz`. The 58,222 / 3,885 / 5,274 train / validation / test frames each contain 129 bytes. For each of 101, 202, 303, every family used the same seed permutation, 512 batches of 16 × 128 predictions, **1,048,576** training targets and all 675,072 test targets. AdamW, constant rate, norm clip 1. Each rate got a separate 64-step pilot on the training prefix, scored on the same 256 validation frames (permutation seed 11). Rates were 0.003 and 0.006, or 0.001 and 0.003 for native EML. The winner restarted from scratch. No checkpoint or rate choice used test data. This tests a short budget, not convergence.

| Arm | Trainable | Non-emb. | Payload B | MACs incl. attention at 128 | Arithmetic FLOPs at 128 | State + KV B at 512 | 101 | 202 | 303 | Mean ± SD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 | 100,064 | 84,704 | 200,128 | 114,240 | 235,204 | 491,520 | 1.8622 | 2.0171 | 1.9599 | 1.9464 ± 0.0783 |
| FP32 | 100,064 | 84,704 | 400,256 | 114,240 | 235,204 | 491,520 | 1.8622 | 2.0175 | 1.9599 | 1.9466 ± 0.0785 |
| B1 | 100,064 | 84,704 | 86,240 | 114,240 | 235,204 | 491,520 | 1.8827 | 2.0320 | 1.9898 | 1.9682 ± 0.0770 |
| Small | 43,120 | 33,904 | 86,240 | 51,840 | 109,020 | 294,912 | 2.1090 | 2.1717 | 2.1633 | 2.1480 ± 0.0340 |
| Small32 | 21,560 | 15,416 | 86,240 | 27,264 | 59,356 | 196,608 | 2.3906 | 2.3214 | 2.3976 | 2.3699 ± 0.0421 |
| Byte | 43,120 | 27,760 | 86,240 | 57,296 | 121,164 | 491,520 | 2.4036 | 2.4231 | 2.4442 | 2.4237 ± 0.0203 |
| Flop | 66,824 | 51,464 | 133,648 | 81,000 | 168,428 | 491,520 | 2.3082 | 2.3539 | 2.3216 | 2.3279 ± 0.0235 |
| W1 | 42,824 | 27,464 | 86,240 | 81,000 | 168,428 | 491,520 | 2.1984 | 2.2700 | 2.3924 | 2.2869 ± 0.0981 |
| W2 | 42,972 | 27,612 | 86,240 | 81,000 | 168,428 | 491,520 | 2.4158 | 2.4118 | 2.4461 | 2.4246 ± 0.0187 |
| Group | 42,828 | 27,468 | 86,240 | 104,232 | 214,604 | 491,520 | 2.3501 | 2.3568 | 2.4386 | 2.3818 ± 0.0493 |
| DCT | 42,828 | 27,468 | 86,240 | 80,472 | 167,376 | 491,520 | 2.3772 | 2.3389 | 2.3891 | 2.3684 ± 0.0263 |
| B2 | 100,064 | 84,704 | 116,608 | 72,480 | 153,522 | 491,520 | 2.7560 | 2.6473 | 2.7034 | 2.7022 ± 0.0543 |
| Native | 100,064 | 84,704 | 200,128 | 114,240 | 237,042 | 491,520 | 2.6280 | 2.5275 | 2.6027 | 2.5861 ± 0.0522 |
| B3 | 100,064 | 84,704 | 200,128 | 114,240 | 237,042 | 491,520 | 2.6070 | 2.6046 | 2.6949 | 2.6355 ± 0.0515 |
| Real | 100,064 | 84,704 | 200,128 | 83,520 | 170,156 | 960 | 1.8317 | 1.9114 | 1.8591 | 1.8674 ± 0.0405 |
| W3 | 100,064 | 84,704 | 200,128 | 83,520 | 170,636 | 960 | 1.6778 | 1.7491 | 1.7891 | 1.7386 ± 0.0564 |
| Real4 | 100,064 | 84,704 | 200,128 | 98,880 | 202,680 | 246,240 | 1.7284 | 1.8292 | 1.7626 | 1.7734 ± 0.0512 |
| W4 | 100,064 | 84,704 | 200,128 | 98,880 | 202,920 | 246,240 | 1.5670 | 1.7138 | 1.6787 | 1.6532 ± 0.0767 |
| RealHybrid | 100,064 | 86,752 | 200,128 | 99,008 | 203,370 | 213,824 | 1.7031 | 1.8170 | 1.7981 | 1.7727 ± 0.0610 |
| Hybrid | 100,064 | 86,752 | 200,128 | 99,008 | 203,786 | 213,824 | 1.5795 | 1.7229 | 1.7460 | 1.6828 ± 0.0902 |

| Difference (first minus second) | Mean | Paired 95% CI | Lower loss seeds |
|---|---:|---:|---:|
| W2-Byte | +0.00094 | [-0.01063, +0.01160] | 1/3 |
| W2-Flop | +0.09671 | [+0.05876, +0.12385] | 0/3 |
| W2-Small | +0.27656 | [+0.24106, +0.30597] | 0/3 |
| W2-Small32 | +0.05473 | [+0.02538, +0.08988] | 0/3 |
| W2-B1 | +0.45643 | [+0.38151, +0.53179] | 0/3 |
| W2-B0 | +0.47818 | [+0.39660, +0.55221] | 0/3 |
| W3-B0 | -0.20779 | [-0.26728, -0.17156] | 3/3 |
| W3-Real | -0.12877 | [-0.16210, -0.07142] | 3/3 |
| W4-B0 | -0.29326 | [-0.30343, -0.28204] | 3/3 |
| W4-Real4 | -0.12024 | [-0.16091, -0.08466] | 3/3 |
| Hybrid-B0 | -0.26358 | [-0.29381, -0.21527] | 3/3 |
| Hybrid-RealHybrid | -0.08991 | [-0.12334, -0.05342] | 3/3 |

Numbers are nats per byte, sample SD across seeds. The [ledger](../../experiments/wave_killtest/ledger.py) uses 2,048 paired bootstrap replicates, resampling three seeds and 5,274 aligned test frames with replacement. Frame dependence within a document can narrow intervals. Three independent seeds provide limited precision. Raw frame losses and pilot scores are in the per-arm NPZ files.

### Direction 2

The same two-layer, four-head, width-60, FFN-164 MuP Transformer supplies B0, FP32 and post-training B1. Layer norms have no affine parameters. The untied 256 × 60 embedding costs 30,720 BF16 bytes, biases 2,368 bytes. The [R3 quantizer](../../experiments/r3_complex_log8/complex_lm_killtest.py) uses W4A16 with BF16-rounded projection inputs. Widths 60 and 164 need a zero-padded last group for the original helper. The [packer](../../experiments/wave_killtest/pack.py) drops padding codes and retains every FP32 scale. **41,760 packed weight bytes + 11,392 scale bytes + 33,088 other bytes = 86,240 bytes**. Using the actual embedding, partial groups and FP32 scales supersedes the plan's rough 55–65 KB estimate. The ledger records SHA-256 and measured payload length for each trained deployment. No scale downcast or omitted head. All payloads assume a fixed, headerless architecture. Evaluation emulates these formats with FP32 accumulation. FP32 and B0 are full-size anchors. Small (36/96 BF16) and Small32 (24/44 FP32) omit QKV biases, plus one up bias for Small, for an exact dense byte match.

All 13 linear maps including the readout were replaced for W1/W2 and both rank controls. For W2, K in Q/K/V/O order across layers is five 11s then three 10s, with 12 up, 15 down, 9 readout. W1 stores the same frozen midpoint grid. W2 learns all 148 FP32 frequencies and self-organizes channels from scratch. Carrier scaling √(2/input width) can be absorbed into the coefficients. Byte uses six ranks of 11 then two of 10, up 10, down 15, head 16. Flop uses rank 2K per layer. Group splits output rows in half with independent frequencies. DCT learns real cosine frequencies at half-offset coordinates. These last two use up 10 and head 11. B2 uses the repository's folded grouped projection. Native is the full-width single-parameter FullSinh control from readout recovery. B3 additionally trains its effective coefficients directly.

**Compute interpretation.** W2 and Flop each use 50,280 projection MACs and 168,428 arithmetic FLOPs at token 128 under the streaming convention below. W2 additionally needs 12,000 angle multiplies, 24,000 sin/cos evaluations and 24,000 scaling multiplies per basis generation. Reusing a full FP32 carrier table would add 96,000 resident bytes. The equal-payload comparison regenerates carriers. The equal-FLOP control matches the factored products exactly. Charging generation makes the wave implementation strictly more expensive. Byte needs only 26,576 projection MACs. These are manual algebraic counts. No automatic trig factoring is claimed.

### Direction 3

The two-layer W3 replaces both attention blocks. W4 replaces just the first, following the plan's L=2 anchor. Hybrid implements the requested **two recurrent layers then one attention layer**, width 52, FFN 128. Its B projections and attention QKV omit biases for exact parity. Real, Real4 and RealHybrid match the respective topology, injections, projections, parameter count, state and KV. All have 100,064 parameters, 200,128 payload bytes. A width-d recurrent layer uses 2d real lanes and independent learned real decays or d complex modes with learned phase. Both have 2d transition parameters, identical initial radii and 4d² combined B/C MACs. The residual supplies the direct path. Phase costs four additional arithmetic operations per mode over two scalar decays. Standard real GELU is shared. No polar representation or conversion is used.

The causal convolution kernel is exp(t(−exp(ν)+iω)), zero-padded to 2T for training and full-sequence evaluation. Frequencies are periodic modulo 2π. The [probe](../../experiments/wave_killtest/probe.py) also executes the recurrence step by step. The separate 512-target diagnostic concatenates four adjacent test frames, retaining 513 bytes per group for 64 groups. Document boundaries and rejected windows are unavailable in the NPZ, so these are packed windows. The 128-target evaluation decides the gate.

| Arm | Packed 512 NLL | Scope 128 / 512 | Two hops 128 / 512 | Three hops 128 / 512 | Worst INT8 Δ NLL | Unstable modes |
|---|---:|---:|---:|---:|---:|---:|
| B0 | 1.9951 | 71.88% / 73.70% | 1.04% / 0.26% | 1.82% / 0.26% | — | — |
| Real | 1.8360 | 0.00% / 0.00% | 0.00% / 0.00% | 0.00% / 0.00% | — | — |
| W3 | 1.6961 | 0.00% / 0.00% | 0.26% / 0.00% | 0.00% / 0.00% | +0.000383 | 0 |
| Real4 | 1.7643 | 90.89% / 89.58% | 0.52% / 0.26% | 0.78% / 0.52% | — | — |
| W4 | 1.6320 | 94.01% / 92.19% | 0.00% / 0.00% | 0.00% / 0.00% | +0.000406 | 0 |
| RealHybrid | 1.7672 | 87.76% / 86.98% | 0.52% / 0.26% | 0.26% / 0.26% | — | — |
| Hybrid | 1.6541 | 79.17% / 77.60% | 0.00% / 0.00% | 0.26% / 0.00% | +0.000187 | 0 |

W4 used 246,240 bytes at 512 vs 491,520 for B0 (49.90% less). Hybrid used 213,824 (56.50% less). Both retained over 90% of B0's direct reversal accuracy, including at length 512 alone. W3 beat Real on NLL but failed the direct test. The locked dominance condition therefore did not trigger. The plan gives a relative scope threshold and no absolute multi-hop threshold. Applying it to direct reversal is an interpretation. Pooling all six slices also preserves the relative result for both hybrids. Requiring 90% retention on **every** slice would fail on multi-hop.

**Scope protocol.** After measuring LM loss, fine-tune a separate copy for 192 updates on 1,536 matched pairs at length 128, AdamW 0.002. Training uses “set / get” and semicolon separators, evaluation uses “case / find” and bars. For each randomly named key, swap only accept and ignore. The two candidate values are distinct digits or start disjoint paths ending in distinct digits. Shuffle downstream bindings, pad the gap with dots and ask for the key. Test 128 pairs per seed, length and hop count with identical held-out examples across arms and seeds. Greedy prediction over all 256 bytes must get **both** members right. This is a one-byte endpoint test, with no partial credit. Direct scope is the one-binding reversal averaged over both lengths. Two- and three-binding reversal are shown separately. The ledger also gives individual prompt hits. Random templates test controlled reversal, with no claim of prose transfer.

**Stability.** Quantize the BF16-stored phase increment on a 65,536-bin circle and round both Cartesian components after each injection to signed INT8 with a per-example, per-layer FP32 maximum scale. The test charges that extra scale. No polar state angle exists. Record the NLL change against the BF16-weight, FP32-state baseline and check radii and nonfinite coordinates over 4,096 forced steps on the test prefix. The explicit scan and FFT can round differently before subsequent BF16 projections. The ledger records the maximum logit difference on eight frames. This is a finite simulation, with no claim of general stability.

### Resource conventions

[Accounting code](../../experiments/wave_killtest/account.py) separates trainable scalars, persistent tensors, state, traffic, arithmetic and special functions. At token T the FP32 resident cache is 8dT bytes per attention layer and 8d per recurrent layer. Read previous KV and state once, append the new KV and overwrite state once. These are logical streaming bytes, excluding temporary workspaces and hardware cache effects. The JSON lists T = 128, 512, 2048 and 8192. Its operation counts describe one causal streaming token, independent of the batched training FFT. Each multiply or scalar arithmetic operation costs one, each dot of length n costs 2n−1 before bias. Include attention scaling, lag addition, stable softmax arithmetic, mean/variance normalization, residuals, GELU and recurrence. Count exponentials, log1p, reciprocal square roots, erf and native compound functions separately. Comparisons, casts, indexing and final loss are excluded. Coefficient preparation, INT4 dequantization and carrier work are separate from steady-state FLOPs. Only parameters or fixed buffers are resident in the payload budget.

## Bilinear Gate 1 — rank audit

[Catalog](../../EML-based%20Products/eml-fast-bilinear/README.md) · [Gate plan](../../EML-based%20Products/eml-fast-bilinear/KILLTEST_PLAN.md) · [Lean identities](../../lean/EML/BilinearKernels.lean) · [Audit](../../experiments/fast_bilinear_gate/audit.py)

The audit cross-checks product variables in all 13 Lean statements and C functions against the existing R1CS report. Lean proves denominator-cleared identities over CommRing. Cancellation needs appropriate hypotheses. No fresh Lean build or minimality proof is implied. Classification concerns the count for the generic stated operation. A known construction attaining the count suffices for `RECOVERED_CLASSICAL`, even if the decomposition differs. A strictly better elementary construction for the same problem earns `LEAN_FORMALIZATION_VALUE_ONLY`. There is **no demonstrated GENUINELY_NEW_RANK**.

| Kernel | Naive → catalog | Divisor | Classical comparison | Classification |
|---|---:|---:|---|---|
| cl20_7mult | 16 → 7 | 2 | Real Cl(2,0) ≅ M₂(R), Strassen 7 | RECOVERED_CLASSICAL |
| sym2_matmul_6mult | 8 → 6 | 2 | 2 × 3 symmetric matrix–vector products | RECOVERED_CLASSICAL |
| so3_cross_5mult | 6 → 5 | 1 | Alternating determinant tensor 5 | RECOVERED_CLASSICAL |
| winograd_f23_4mult | 6 → 4 | 2 | F(2,3), 2+3−1 | RECOVERED_CLASSICAL |
| winograd_f33_5mult | 9 → 5 | 6 | F(3,3), 3+3−1 | RECOVERED_CLASSICAL |
| rect232_matmul_11mult | 12 → 11 | 1 | Hopcroft–Kerr 11, also 7+4 | RECOVERED_CLASSICAL |
| sym3_matmul_18mult | 27 → 18 | 1 | 3 × 6 symmetric matrix–vector products | RECOVERED_CLASSICAL |
| cl30_21mult | 64 → 21 | 2 | Real Cl(3,0) ≅ M₂(C), 7 × 3 | RECOVERED_CLASSICAL |
| dual_quat_24mult | 48 → 24 | 2 | ac, ad, bc at 8 each, ε²=0 | RECOVERED_CLASSICAL |
| cmat2_21mult | 32 → 21 | 1 | Strassen × Gauss, 7 × 3 | RECOVERED_CLASSICAL |
| quat_8mult | 16 → 8 | 2 | Howell–Lafon 8 | RECOVERED_CLASSICAL |
| sym4_matmul_44mult | 64 → 44 | 1 | 4 × 10 = **40** | LEAN_FORMALIZATION_VALUE_ONLY |
| mat333_23mult | 27 → 23 | 1 | Laderman 23 bilinear; Makarov 22 and Rosowski 21 commutative | RECOVERED_CLASSICAL (`SUBOPTIMAL_COMMUTATIVE`) |

[Strassen (1969)](https://doi.org/10.1007/BF02165411), [Hopcroft–Kerr (1971)](https://fmm.univ-lille.fr/2x2x3.html), [Howell–Lafon (1975)](https://hdl.handle.net/1813/6458) and the [Clifford classification](https://en.wikipedia.org/wiki/Classification_of_Clifford_algebras) give the relevant building blocks. Gauss's three-product complex multiplication recovers the mixed term from (a+b)(c+d)−ac−bd, the same split used in Karatsuba. [Winograd filtering](https://openaccess.thecvf.com/content_cvpr_2016/papers/Lavin_Fast_Algorithms_for_CVPR_2016_paper.pdf) uses the transposed convolution / Toom–Cook evaluation and interpolation count. Pairing a cross product with a third vector gives the [3×3 determinant tensor](https://arxiv.org/abs/1801.00496). This differs from multiplying two skew matrices, as corrected in E-003.

For symmetric A and each column x, start with yᵢ = (sumⱼ Aᵢⱼ)xᵢ. For i < j add Aᵢⱼ(xⱼ−xᵢ) to yᵢ and subtract the same term from yⱼ. This [symmetric matrix–vector construction](https://www.stat.uchicago.edu/~lekheng/work/struct.pdf) uses n+n(n−1)/2 products per column over integers without division. Thus even an unrestricted right operand needs only 40 at n=4. The regression test checks all packed symmetric basis pairs.

[Laderman (1976)](https://www.sciencedirect.com/science/article/pii/S0747717120301139) gives a separated bilinear count valid for noncommuting entries. [Rosowski (2019)](https://arxiv.org/abs/1904.07683) documents Makarov's 1986 **22** and gives **21** in the commutative model. Mixed-input products can matter to R1CS, but do not lower the separated tensor rank by that argument. [Kauers–Moosbauer (2022)](https://arxiv.org/abs/2212.01175) search by flip graphs. Search provenance alone establishes no record, and general matrix results over characteristic two do not settle these restricted integer tensors.

There is a further field-specific caveat. BN254's scalar modulus ends in 5617, hence is 1 modulo 4. With s² = −1, quaternion generators can be represented by diag(s,−s) and the matrix with rows (0,1), (−1,0). Their four basis matrices span M₂, yielding a seven-product field alternative. Evaluating a formal complex unit at ±s similarly splits complex matrices into two real-coordinate matrices over that field. The 8- and 21-product generic counts carry no field-optimality claim.

### Signed overflow

[B12](RESEARCH_TANGENTS.md) describes an earlier revision. [The reproducer](../../experiments/fast_bilinear_gate/overflow.py) compiled the parent of `3954548`, the fix and the working header under GCC UBSan. With only a₀=b₀=−2³¹, the old Cl(2,0) intermediate needs 2⁶⁴ and UBSan exits 1 for signed overflow. Both newer versions exit 0 and return 2⁶². The current header widens before arithmetic to GCC/Clang `__int128`, divides before returning signed low 64 bits, and retains the signed-int32 input contract. This is a compiler extension. The existing full-range test passed endpoints, isolated minimum and 1,024 seeded random pairs per kernel against unbounded Python. [Captured results](../../experiments/fast_bilinear_gate/overflow.json).

## Bilinear Gate 2 — measured CPU and prover costs

[Benchmark](../../experiments/fast_bilinear_gate/bench.c) · [Trials](../../experiments/fast_bilinear_gate/profile.json) · [Arkworks circuit](../../experiments/fast_bilinear_gate/src/main.rs)

On an Intel Core i9-9980HK, GCC 16.2.1 compiled both header paths in one translation unit with `-std=c99 -O3 -march=native`. Each arm loops over independent signed 16-bit samples carried in int64 arrays. The catalog's unrolled textbook reference computes the full naive products using the same wide intermediate contract. The timed loop includes transforms, loads, stores and divisions. Input generation and exact output comparison are outside. A compiler memory barrier protects repeated batches. Each sample covers 65,536 calls. Discard two alternating warm-up pairs and compare the medians of twelve alternating pairs per batch. Speedup is reference time divided by catalog time. All 39 medians favor the reference. This shared machine had concurrent CPU jobs, so small timing differences deserve caution.

| Kernel | × at 256 | × at 4,096 | × at 65,536 | Ref ns/call at 65,536 | Catalog ns/call at 65,536 |
|---|---:|---:|---:|---:|---:|
| cl20_7mult | 0.300 | 0.308 | 0.491 | 23.6 | 48.0 |
| sym2_matmul_6mult | 0.188 | 0.261 | 0.460 | 16.2 | 35.2 |
| so3_cross_5mult | 0.635 | 0.598 | 0.904 | 18.9 | 21.0 |
| winograd_f23_4mult | 0.256 | 0.295 | 0.509 | 14.6 | 28.7 |
| winograd_f33_5mult | 0.128 | 0.150 | 0.420 | 24.0 | 57.2 |
| rect232_matmul_11mult | 0.207 | 0.251 | 0.719 | 31.2 | 43.4 |
| sym3_matmul_18mult | 0.167 | 0.112 | 0.331 | 56.0 | 169.3 |
| cl30_21mult | 0.272 | 0.254 | 0.411 | 67.4 | 163.7 |
| dual_quat_24mult | 0.206 | 0.187 | 0.397 | 66.2 | 166.8 |
| cmat2_21mult | 0.300 | 0.214 | 0.536 | 62.1 | 115.8 |
| quat_8mult | 0.244 | 0.274 | 0.384 | 26.4 | 68.8 |
| sym4_matmul_44mult | 0.159 | 0.211 | 0.401 | 101.3 | 252.3 |
| mat333_23mult | 0.261 | 0.229 | 0.711 | 71.7 | 100.9 |

### BN254 proving

The workload is a local, synthetic batch of 32 quaternion products with eight private signed 16-bit components each and four public results each. This is an actual Arkworks 0.5 Groth16 proof workload, with no external customer trace. The two circuits use the catalog's Rust gadget and a textbook Hamilton product respectively. Both range-check 4,096 bits and enforce 128 public equalities. Test RNG and development setup only. Single Rayon thread, two discarded warm-up pairs and eight alternating measured pairs. All 20 proofs verified and their public outputs agreed. Setup and proof verification are excluded from prover time.

| Median wall time or share | Reference | Catalog |
|---|---:|---:|
| Standalone witness construction and finalization | 36.156 ms | 40.685 ms |
| R1CS satisfaction check | 6.285 ms | 7.476 ms |
| Groth16 proof including its own witness generation | 423.666 ms | 407.987 ms |
| Within proof, constraint synthesis | 10.614 ms | 12.386 ms |
| Within proof, linear combination inlining | 23.468 ms | 30.946 ms |
| Within proof, QAP map including FFTs | 68.990 ms (16.03%) | 65.663 ms (17.15%) |
| Within proof, A/B/C accumulation including MSM | 318.533 ms (74.05%) | 296.791 ms (71.55%) |
| Hash transcript inside Groth16 | 0% | 0% |
| Separate SHA-256 of 4,096 public assignment bytes | 0.090 ms | 0.089 ms |
| Preflight witness + check + proof | 466.779 ms | 458.526 ms |

Stage times and per-trial shares are independently median-aggregated. Arkworks timers group FFTs with polynomial work and MSM with accumulator work. Groth16 has no Fiat–Shamir hash phase here. The optional hash of internal limbs includes byte collection and is outside the proof. The preflight row pays twice for witness construction, as a caller that checks before proving would.

**PARK_REFERENCE_LIBRARY.** Exactly 512/4,736 = 10.81% of reference constraints are quaternion products. They fall to 256/4,480. With the [locked plan](../../EML-based%20Products/eml-fast-bilinear/KILLTEST_PLAN.md) and cost ratio 8/16, 1/(1−f+f×8/16) = **1.0571×**. This is a constraint-proportional estimate, not a universal wall-time bound. A 1.10× estimate requires at least 18.18% eligible work at this ratio. Proof-only measured **1.0384×**, with individual paired ratios 0.885–1.135×. Preflight plus proof measured **1.0180×**. Neither median clears the gate. The measured circuit says nothing definitive about a customer with a different operation mix.

## Reproduction

From the root with NumPy and CPU PyTorch available, use the commands below. The extra C and proof work requires GCC and Cargo. Cargo fetches the locked Arkworks dependencies. Only the named experimental directories receive intermediates. Run training before probing on a fresh checkout. The runner skips existing NPZ/checkpoint pairs. The ledger can be rebuilt from the small saved results without the checkpoints.

```bash
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TMPDIR="$PWD/experiments/wave_killtest"
.venv/bin/python -B -m experiments.wave_killtest.run
.venv/bin/python -B -m experiments.wave_killtest.pack
.venv/bin/python -B -m experiments.wave_killtest.probe
bash experiments/fast_bilinear_gate/profile.sh
python3 -B experiments/fast_bilinear_gate/profile_gate.py
python3 -B experiments/fast_bilinear_gate/overflow.py
.venv/bin/python -B -m experiments.wave_killtest.ledger
.venv/bin/python -B -m unittest tests.test_wave_and_bilinear_killtest
```
