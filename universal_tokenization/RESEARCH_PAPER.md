# How much multimodality can tokenization supply?

*ExperimentEML · local research draft · 17 December 2026*

## Abstract

A shared EML operation can process heterogeneous observations without making their meanings identifiable. A Lean proof characterizes exact deterministic sharing by consistency on token fibers. A two-state counterexample rules out automatic alignment from perfect reconstruction. In a controlled five-view world, frozen image-to-caption retrieval averaged 1.86% Recall@1 against 1.56% chance. A 3,088-parameter adapter reached 25.78%. Replacing one image channel with neighborhood statistics brought retrieval to the 50% information ceiling with 64 paired examples. Grayscale input sharply reversed the advantage. One local language-model block accepted projected visual rows, but hardware support beyond the embedding format remains open.

## 1. Question

Which parts of perception can a common code eliminate? [Perceiver IO](https://arxiv.org/abs/2107.14795) shares computation through latent attention. [CLIP](https://arxiv.org/abs/2103.00020) learns agreement through pairs. [ImageBind](https://arxiv.org/abs/2305.05665) uses a hub, and [Transfusion](https://arxiv.org/abs/2408.11039) retains distinct training objectives. These choices separate architectural sharing from statistical identification. [Multi-view identifiability results](https://arxiv.org/abs/2303.09166) motivate specifying what the views actually share. We test an especially weak common processor so the contribution of supervision is visible.

## 2. Deterministic feasibility and statistical ambiguity

Given the disjoint union of observations, combine their tokenizers into T. A shared map into a nonempty output space realizes answer g exactly iff g is constant on each fiber of T. A function cannot split identical inputs. Conversely, use the common answer on occupied fibers and a default elsewhere. This is formalized in [Alignment.lean](Alignment.lean). It concerns existence with unlimited capacity. With fixed separate decoders the feasible output sets must instead intersect on each fiber.

Even identical marginals and invertible encoders do not identify the required relative coordinates. A uniform bit and its complement have identical distributions and inverse decoders, yet the same answer cannot be read from both without a convention. A dictionary, known paired events or an asymmetric environment can supply such a convention. In an orthogonal model, fitting r independent directions leaves a free orthogonal action on the remaining d−r dimensions. Our 16-dimensional synthetic experiment reached 100% retrieval of 64 unseen vectors with 15 anchors in every run while minimum-norm map error remained one in Frobenius norm. A sixteenth independent anchor reduced mean error below 3×10⁻¹⁴. Finite retrieval success cannot certify exact identification. See [proofs and assumptions](ALIGNMENT_THEORY.md).

## 3. Experimental design

We enumerate eight independent binary scene factors before splitting. Views are planar images, short video, impact sounds, structured descriptions and templated English. Each fold holds out combinations of shape, count, color and side. Two randomized runs per fold vary row sampling, corruptions and masks. The four folds reuse a finite grid. Reported standard deviations describe this design. They do not estimate uncertainty across independent environments.

Each view produces a 192-dimensional measurement vector. The common map normalizes, applies EML(x,e) to a scaled input and normalizes again. Text and symbols hash words. Stills use spatial patch means. No visual channel is assigned a matching word index. A ridge adapter predicts the leading 16 training-caption coordinates. Masked prediction adds corrupted contexts with a frozen latent target. Pair controls use the same target distribution. Full procedure and deviations are in the [experiment log](EXPERIMENT_LOG.md).

Two scenes that differ only in motion yield an identical still. In a 64-caption gallery they form 32 such pairs, limiting average exact top-one accuracy to 32/64. The audio gallery has eight distinct waveforms. We also score agreement on every jointly recoverable factor, defined by constancy within each view's full-grid observational equivalence classes. This distinguishes missing information from mistaken alignment.

## 4. Numerical observations

| Image → caption | Pairs | Exact R@1 (%) | All seven visible factors (%) |
|---|---:|---:|---:|
| Frozen | 0 | 1.86 ± 1.63 | 4.88 |
| Untagged shared PCA | 0 | 1.17 ± 1.39 | 2.34 |
| Separate factor-supervised encoders | 0, labels supplied | 25.00 ± 0.00 | 50.00 |
| Patch adapter | 32 | 15.23 ± 3.10 | 30.47 |
| Patch adapter | 192 | 25.78 ± 0.84 | 51.56 |
| Masked shared predictor | 192 | 25.78 ± 2.77 | 51.56 |
| Local pattern adapter | 32 | 43.36 ± 4.07 | 86.72 |
| Local pattern adapter | 64 | 50.00 ± 0.00 | 100.00 |

The frozen experiment alone cannot prove impossibility. It does show how little this specific arithmetic achieves without pairing. Shuffled training gave 1.52% for patches and 1.65% for local patterns across repeated permutations. A supervised readout identified the source modality of every untagged frozen vector. Source identity was statistically obvious while the cross-view semantic correspondence was weak.

**Why investigate local patterns?** A readout trained on caption codes and transferred to patch predictions got shape wrong on every held-out case, although count and side were recovered perfectly. Training correlations permit shortcuts. This failure does not establish a unique causal explanation. We replaced green patch averages with a histogram of relative foreground neighborhoods while retaining red, blue, width, paired prefixes and ridge budget. This exploratory intervention reached the ceiling at 64 pairs, the first tested successful local budget. It also retained the ceiling at 192 pairs under a one-pixel shift, where ordinary patches achieved 12.89%. Grayscale removes the chromatic foreground cue. Local retrieval then fell to 11.72%, below 28.91% for patches. The engineered measurement captures structure under specific rendering assumptions. It does not remove the need to learn correspondence.

**Other views and geometry.** With 192 pairs the patch-to-symbol adapter reached 28.12%. Video-to-text reached 35.94% with 15.08 points of run variation. Audio-to-text reached 12.50% exact and 100% on common factors. The five-context predictor retained that audio result but dropped still retrieval to 20.31%. Sphere inputs obtained 20.70%, log inputs 18.75%, and polar inputs 27.73% versus 26.17% for an equally wide quadratic variant. There is little basis for imposing a common geometry. [All metrics](BENCHMARK_RESULTS.md) include reverse retrieval, collapse diagnostics and timings.

## 5. Existing components

On one fold, using means of actual R1 token embeddings as teacher coordinates, 192 pairs gave 15.63% with the repository's small trained panoramic JEPA student, 35.94% with a compressed V-JEPA 2.1 patch projection, and 50% with local patterns. These branches differ in preprocessing and width. The last branch gave 46.88% after passing both reconstructed visual rows and caption means through one frozen R1 block. The small JEPA branch fell from 17.19% in reconstructed row space to 10.94% after that block. These comparisons motivate studying where alignment is lost. They do not test dialogue, full attention over prefixes, or an entire pretrained network.

The [hardware investigation](HARDWARE_COMPATIBILITY.md) verifies a numerical and address contract using a separate HDL probe. The existing executor expects vocabulary IDs and reads constant rows. An unchanged arithmetic unit is plausible for host-prepared values. A continuous stream, noncausal attention, new storage and unmodified scheduling have not been demonstrated together.

## 6. Limits and decision

This pilot uses clean synthetic views, a fixed grammar, hand-designed visual features, repeated folds and a teacher built from all unpaired training captions. There is no independent confirmation of the selected descriptor. Scores cannot establish a smallest neural architecture, general sample complexity or a shared predictive world model. Only the finite observation classes and restricted ambiguity models support exact minima.

The most defensible next test is a locked change of renderer and vocabulary with matched pairs, including achromatic foregrounds and nuisance backgrounds. Compare contrast-based neighborhoods with learned local features and a simpler patch adapter. Defer large training and device work until the improvement survives. The present result supports a shared execution interface plus explicit measurement and alignment assumptions.
