You are the requested interactive research agent. Only write under universal_tokenization/ in this repo. No cloud changes, no external publication, no agents of your own. I handle cross-review. Use small local CPU jobs, limit BLAS threads. Save this complete directive there. Give visible progress updates.

# Research Directive: Native Multimodality Through Universal EML Tokenization

Project: ExperimentEML
Agent role: Autonomous mathematical researcher and computational implementation engineer

## 1. Central objective

Investigate whether native multimodality is fundamentally a tokenization
problem when all modalities operate through a common EML computational
substrate.

The central hypothesis is that text, images, audio, video, geometry and
mathematical expressions are different parameterizations of information
that can be represented within a shared latent space and processed by
the same computational machinery.

Determine precisely what must change at the encoding boundary and what
can remain invariant throughout the model and hardware architecture.

Do not assume the hypothesis is true. Establish its mathematical
conditions, limitations and computational consequences.

## 2. Repository investigation

Before implementing anything, inspect the existing ExperimentEML
repository, particularly:

- EML language model and scaling experiments.
- DeepSeek and Qwen reference implementations.
- JEPA 2.0 and V-JEPA 2.1 experiments.
- Panoramic and spherical vision research.
- EML positional representations.
- Signed logarithmic arithmetic.
- Infinity Information Algebra.
- Riemann sphere and complex logarithmic representations.
- Existing expression-tree discovery infrastructure.
- Zero-multiplier FPGA architecture.
- Current 64-lane R1 computational core.
- Existing Lean proofs and verification infrastructure.

Read HANDOFF.md and relevant research documentation.

Identify reusable components and actual integration boundaries.

Keep all new work isolated from stable production functionality and
the ongoing AWS FPGA campaign.

## 3. Mathematical foundation

Let each modality m possess an observation domain X_m.

Investigate tokenization maps

T_m : X_m → L^(n_m)

where L is a common latent space.

Let the shared computational operator be

F : L^n → L^k

and modality-specific reconstruction maps be

D_m : L^k → X_m.

Investigate the necessary and sufficient conditions under which F
can remain independent of modality.

Distinguish rigorously between:

- Sharing dimensionality.
- Sharing numerical representations.
- Sharing arithmetic operators.
- Sharing latent coordinates.
- Sharing semantic representations.
- Sharing model weights.
- Sharing learned world models.
- Sharing hardware execution paths.

These are different mathematical properties.

Determine which properties follow from universal tokenization and
which require additional training, constraints or supervision.

## 4. Universal information token

Investigate a generalized token representation beginning with

τ = (v, x, s, p, c)

where:

- v is information content.
- x represents domain coordinates.
- s represents resolution or scale.
- p represents phase or orientation.
- c represents confidence or uncertainty.

This is a candidate representation, not a fixed requirement.

Determine the smallest sufficient representation for each modality.

Investigate whether modality identifiers are necessary or whether
modality can emerge from coordinate structure and statistical content.

Consider:

| Modality | Candidate tokenization |
|---|---|
| Text | Bytes, characters, subwords, semantic units |
| Images | Pixels, patches, frequency components |
| Video | Spatiotemporal patches |
| Audio | Waveform windows, time-frequency components |
| 3D geometry | Points, neighborhoods, spherical patches |
| Mathematics | Expression trees and computational graphs |
| Sensor data | Coordinate-indexed measurements |
| Scientific data | Fields, trajectories and observations |

Investigate continuous and discrete representations.

## 5. A common mathematical description of modalities

Investigate whether each modality can be treated as a sampled field

f_m : Ω_m → V_m

with modality-dependent domain Ω_m and value space V_m.

Examples:

- Text as a discrete ordered field.
- Images as two-dimensional fields.
- Video as three-dimensional spatiotemporal fields.
- Audio as one-dimensional pressure fields.
- Geometry as fields on manifolds.
- Language expressions as fields on graphs or trees.

Investigate whether tokenization can be expressed as a common
localized measurement operator

τ_j = ∫ K_j(x) f(x) dμ(x)

or an appropriate discrete or nonlinear generalization.

Investigate:

- Fourier transforms.
- Wavelets.
- Multiresolution analysis.
- Frames and basis decompositions.
- Spectral graph theory.
- Harmonic analysis.
- Information geometry.
- Sampling theory.
- Rate-distortion theory.
- Neural operators.
- Coordinate-based neural representations.
- Geometric deep learning.

Determine whether these provide a principled universal tokenizer.

## 6. EML as the common computational substrate

The existing primitive is

EML(x,y) = exp(x) − ln(y).

Investigate whether tokenization, projection, attention, aggregation,
normalization and reconstruction can be implemented using the existing
EML arithmetic infrastructure.

Determine:

1. Which transformations already exist in ExperimentEML.
2. Which transformations require new EML constructions.
3. Which require conventional arithmetic at the boundary.
4. Which can remain multiplier-free.
5. Which can run unchanged on the 64-lane architecture.
6. Which introduce unacceptable numerical or computational overhead.

Distinguish theoretical functional expressivity from practical
computational efficiency.

Reuse existing verified identities wherever possible.

Do not claim hardware compatibility solely because a mathematical
expression can be rewritten using EML.

## 7. Logarithmic and spherical tokenization

Investigate the complex logarithmic representation

z = exp(u + iθ)

and its Riemann sphere embedding

X = sech(u) cos(θ)
Y = sech(u) sin(θ)
Z = tanh(u).

Investigate whether token content can be represented through:

- Logarithmic magnitude.
- Phase.
- Orientation.
- Scale.
- Reciprocal symmetry.
- Relative position.
- Frequency.
- Hierarchical residual information.

Compare candidate latent spaces:

- Euclidean vectors.
- Complex vector spaces.
- Unit spheres.
- Products of spheres.
- Hyperbolic spaces.
- Logarithmic coordinate spaces.
- Mixed geometric spaces.

Investigate connections with Infinity Information Algebra, particularly
the preservation of information through extreme magnitudes, cancellation,
finite residues and subleading corrections.

Do not force spherical geometry into the architecture if simpler
representations perform better.

## 8. The alignment problem

Prioritize the following question:

If two modalities occupy the same latent space and use the same
computational operators, under what conditions is semantic alignment
automatic, identifiable or recoverable?

Investigate latent-space symmetries and non-identifiability.

For example, determine what happens when one modality's representation
is transformed by an arbitrary orthogonal matrix, permutation or
invertible nonlinear transformation.

Investigate whether alignment can emerge through:

- Shared tokenization rules.
- Shared positional coordinates.
- Shared statistical normalization.
- Shared codebooks.
- Joint prediction.
- Cross-modal reconstruction.
- Contrastive learning.
- JEPA-style predictive objectives.
- Shared environmental dynamics.
- Temporal synchronization.
- Common geometric invariants.
- Minimal paired supervision.

Construct counterexamples where identical latent dimensions and
arithmetic fail to produce shared semantics.

Determine the minimum additional information needed to resolve these
ambiguities.

## 9. Central research hypotheses

H1: Every investigated modality admits a useful representation through
a common token interface.

H2: A shared EML computational core can process different modalities
without changes to its fundamental arithmetic architecture.

H3: Coordinate-aware tokenization can reduce or eliminate explicit
modality-specific architectural components.

H4: A mathematically structured tokenizer can reduce the amount of
paired data needed for semantic alignment.

H5: Logarithmic magnitude and phase provide useful common information
channels across modalities.

H6: JEPA-style latent prediction can provide a common learning objective
for multiple modalities.

H7: Native multimodality can emerge without modality identifiers under
appropriate identifiability conditions.

H8: A fixed 64-lane arithmetic architecture can support multimodal
execution through changes to token preparation and scheduling alone.

H9: There exist fundamental information-theoretic limits preventing
universal semantic alignment from tokenization alone.

H10: A common tokenizer can provide measurable advantages in parameter
efficiency, memory traffic, computational cost or transfer learning.

Classify each hypothesis according to evidence.

## 10. First computational experiment

Begin with a small controlled synthetic world containing shared
underlying generative variables.

Generate scenes containing:

- Shapes.
- Colors.
- Counts.
- Relative positions.
- Orientations.
- Sizes.
- Motion.
- Simple physical relationships.

Render the same underlying scene into multiple modalities:

- Images.
- Text descriptions.
- Structured symbolic expressions.
- Audio or synthesized sound events.
- Short video sequences where practical.

Maintain exact ground-truth correspondence.

Prevent information leakage through sample identifiers, ordering,
metadata and deterministic encoding shortcuts.

Split by unseen combinations of generative factors, rather than relying
only on random sample splits.

## 11. Required experimental comparisons

Implement matched experimental arms.

### A. Conventional baseline

Separate modality encoders with learned projection into a shared space.

### B. Tokenization only

Deterministic modality tokenizers feeding a frozen common model.
No learned alignment and no paired training.

### C. Shared tokenizer and shared training

Common token representation and shared model weights, without explicit
cross-modal alignment loss.

### D. Minimal learned alignment

Common token representation with a small learned projection or adapter.

### E. Shared JEPA

Common representation trained through cross-modal latent prediction.

### F. Logarithmic and spherical tokenization

Evaluate the proposed EML-compatible geometric representation.

### G. Modality-blind execution

Remove explicit modality identifiers and evaluate whether the model
can infer the appropriate structure from the tokens.

### H. Negative controls

Include shuffled pairings, random rotations, random projections,
scrambled coordinates and mismatched semantic correspondences.

Match parameter counts, compute budgets, training exposure and
evaluation protocols wherever possible.

## 12. Evaluation metrics

Measure:

- Cross-modal retrieval accuracy.
- Recall@1, Recall@5 and Recall@10.
- Image-to-text and text-to-image retrieval.
- Cross-modal prediction.
- Reconstruction error.
- Grounded question answering.
- Compositional generalization.
- Zero-shot transfer.
- Few-shot alignment efficiency.
- Representation collapse.
- Effective latent rank.
- Invariance and equivariance.
- Information retention.
- Token count.
- Compression ratio.
- Model parameter count.
- Training cost.
- Inference cost.
- Memory bandwidth.
- Numerical error.
- Hardware execution cycles where measurable.

Report uncertainty across multiple seeds.

Use chance baselines and adversarial controls.

## 13. Existing model integration

After validating the small prototype, investigate practical integration
with the existing JEPA and EML language infrastructure.

Prioritize the following progression:

1. Synthetic image and symbolic token alignment.
2. Synthetic image and natural-language alignment.
3. Existing JEPA visual representations.
4. Frozen language-model processing of visual tokens.
5. Minimal learned visual-to-language projection.
6. Joint predictive training.
7. Audio integration.
8. Video integration.
9. Hardware-compatible token preparation.

Determine whether existing language embeddings can serve as a semantic
coordinate system for other modalities.

Measure how much adaptation is required.

Avoid expensive training until the controlled experiments establish
a credible reason to scale.

## 14. Hardware integration

Treat the existing 64-lane R1 computational core as a fixed constraint
for the initial hardware investigation.

Do not modify the active FPGA implementation.

Develop an isolated compatibility layer and investigate:

- Token width.
- Fixed-point precision.
- Signed logarithmic representation.
- Embedding dimensions.
- Positional metadata.
- Sequence scheduling.
- Attention masks.
- KV cache requirements.
- Memory layout.
- HBM bandwidth.
- DMA traffic.
- Token preparation overhead.
- Latency per modality.
- Additional storage requirements.
- Required instruction-set extensions, if any.

Determine whether multimodal inputs can enter through the existing
embedding activation boundary.

Distinguish clearly between:

- Unchanged arithmetic datapath.
- Unchanged RTL.
- Unchanged memory layout.
- Unchanged model weights.
- Unchanged execution schedule.

Produce a compatibility matrix and a minimal hardware integration plan.

No paid cloud launches, AWS resource changes or modifications to the
ongoing FPGA campaign.

## 15. Literature review

Conduct a targeted literature review using primary sources wherever
possible.

Investigate:

- Perceiver and Perceiver IO.
- Unified-IO.
- Gato.
- ImageBind.
- CLIP.
- Chameleon.
- Transfusion.
- Native multimodal transformer architectures.
- Multimodal tokenizers and shared codebooks.
- JEPA, I-JEPA and V-JEPA.
- Vector quantization.
- Representation alignment.
- Identifiability in multimodal learning.
- The Platonic Representation Hypothesis.
- Neural operator theory.
- Fourier features and positional encoding.
- Complex-valued neural networks.
- Spherical and hyperbolic representations.
- Information bottleneck theory.
- Rate-distortion theory.
- Multimodal world models.

For each relevant approach, identify what is shared, what remains
modality-specific, what assumptions are required and what experimental
evidence exists.

Do not claim novelty without a defensible comparison.

## 16. Implementation architecture

Create an isolated research module following repository conventions.

Suggested structure:

universal_tokenization/
core/
mathematics/
tokenizers/
geometry/
eml/
alignment/
jepa/
synthetic_world/
models/
hardware/
benchmarks/
visualization/
verification/
tests/
research/

Implement reusable interfaces for:

- UniversalToken
- CoordinateSystem
- TokenSequence
- ModalityTokenizer
- SharedLatentSpace
- EMLTokenProcessor
- AlignmentOperator
- ReconstructionOperator
- InformationSignature
- HardwareTokenFormat
- ExperimentResult

Keep exact mathematical descriptions separate from approximate
numerical implementations.

## 17. Interactive visualization

Build an interactive research visualization showing:

- A common underlying synthetic scene.
- Its corresponding image, text, audio and symbolic representations.
- Tokenization of each modality.
- Shared latent-space projections.
- Cross-modal nearest neighbors.
- Alignment before and after training.
- Logarithmic magnitude and phase.
- Spherical representations.
- Information loss through compression.
- Modality separation and semantic clustering.
- Token flow through the shared computational core.

Use visualizations to expose failures as well as successful alignment.

## 18. Mathematical verification

Classify every substantive result as one of:

- Established mathematical identity.
- Formally verified theorem.
- Analytically proven result.
- Numerically supported observation.
- Conjecture.
- Counterexample.
- Failed hypothesis.

Use Lean for suitable mathematical results.

Use existing numerical verification infrastructure where appropriate.

Potential theorem targets include:

- Non-identifiability of independently encoded latent spaces.
- Sufficient conditions for shared semantic alignment.
- Invariance of common operators under coordinate transformations.
- Bounds on information loss through tokenization.
- Minimum token dimension under specified assumptions.
- Equivalence of modality-independent computational graphs.
- Limits of finite-precision universal representations.

Never infer general mathematical truth from finite benchmarks.

## 19. Required research artifacts

Maintain:

- RESEARCH_CHARTER.md
- REPOSITORY_AUDIT.md
- LITERATURE_REVIEW.md
- MATHEMATICAL_FOUNDATIONS.md
- TOKEN_SPECIFICATION.md
- ALIGNMENT_THEORY.md
- EML_INTEGRATION.md
- HARDWARE_COMPATIBILITY.md
- CONJECTURES.md
- THEOREMS.md
- COUNTEREXAMPLES.md
- EXPERIMENT_LOG.md
- BENCHMARK_RESULTS.md
- NOVELTY_ASSESSMENT.md
- RESEARCH_PAPER.md
- HANDOFF.md

Additionally deliver:

- Working implementation.
- Automated tests.
- Reproducible experiment scripts.
- Machine-readable benchmark results.
- Interactive visualization.
- Formal proof files where feasible.
- A prioritized integration roadmap.

## 20. Execution phases

Phase I: Repository audit, literature and mathematical foundations.

Phase II: Universal token specification and synthetic world.

Phase III: Tokenization-only baseline and identifiability experiments.

Phase IV: Learned alignment and shared JEPA experiments.

Phase V: EML arithmetic and geometric representation comparisons.

Phase VI: Existing vision and language model integration.

Phase VII: Hardware compatibility and isolated RTL experiments.

Phase VIII: Research synthesis and paper draft.

Progress autonomously through the phases as evidence and available
resources permit. Do not stop after producing a plan.

## 21. Success criteria

The strongest outcome would be a mathematically justified and
experimentally demonstrated method for native multimodality using a
common EML computational architecture with minimal modality-specific
machinery.

Other valuable outcomes include:

- A universal token representation with measurable transfer advantages.
- A proof identifying exactly when tokenization alone is sufficient.
- A demonstrated reduction in paired training requirements.
- A superior geometric or logarithmic tokenizer.
- An unchanged 64-lane arithmetic datapath supporting multiple modalities.
- A rigorous impossibility result establishing what additional alignment
  information is fundamentally necessary.

Negative results are valid research outcomes.

## 22. Operating instructions

Work autonomously within the available local computational environment.

Inspect the repository before making architectural decisions.

Preserve existing experiments, results, research modules and hardware.

Use small, reproducible experiments before scaling.

Record failures and challenge assumptions.

Seek independent mathematical criticism where useful.

Avoid optimizing experiments to confirm the founder's hypothesis.

Prioritize mathematical truth, explanatory power, computational
efficiency and hardware applicability.

Keep the research isolated and provide regular visible progress updates.

## 23. Guiding research question

If all information ultimately passes through a shared mathematical
and computational substrate, how much of the distinction between
modalities is inherent to information itself, and how much is merely
a consequence of the way we tokenize it?

Determine the smallest representation, alignment mechanism and
computational architecture sufficient to process heterogeneous
information as a unified system.

Begin with the mathematical foundations and the smallest experiment
capable of falsifying the central hypothesis.
