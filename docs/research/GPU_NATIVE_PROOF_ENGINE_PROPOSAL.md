# Research Proposal: GPU-Native Mathematical Proof Engine (`KPE`, Working Name)

- **Status:** `PROPOSAL_ONLY` (planning record — **no cloud rentals, public submissions, pushes, or new experiments executed**)
- **Date:** 29 December 2026
- **Origin:** Coordinated planning handoff from `t10n` + concrete first application motivated by the `eml-certify` exhaustiveness audit across `vLLM`, `pytorch/ao`, and `ggml-org/llama.cpp`.
- **Evidence policy:** All performance targets below are **proposed exploratory thresholds, not achieved results**. Per [TRUST_BOUNDARY.md](../../TRUST_BOUNDARY.md), only independently checked proofs count; untrusted GPU `PASS` flags, random tests, and floating-point agreement alone are insufficient.

---

## 1. Core Research Question & Architecture Principle

**Long-term question:** Can we compete with Lean on supported numerical and circuit proofs — and eventually offer an independent, minimal-TCB checker — by pairing untrusted GPU bulk computation with tiny, deterministic, independently verifiable proofs?

**Design stance (start interoperably, never trust the GPU):**
- **Representation:** Typed shared DAGs, using EML for scalar elementary arithmetic alongside explicit logic and bit-vector semantics (acknowledging that EML's scalar elementary-function expressiveness does *not* supply dependent types, quantifiers, induction, or proof soundness).
- **Untrusted GPU role:** Bulk integer/bit-packed circuit evaluation, proof/rewrite search, and adversarial counterexample generation.
- **Trusted checker role:** Independent deterministic verification (Lean 4 kernel in `P1`, then a tiny deterministic CPU checker cross-checked against Lean in `P2`).
- **Hard soundness rule:** No new axioms and no unchecked GPU oracle. Distinguish strictly between *GPU execution of verified code* and *GPU-assisted proof checking / certificate verification*.

---

## 2. Mandatory Gate 0: Prior-Art Check (Before Building)

Before writing any `KPE` prototype or claiming novelty, complete a written prior-art audit covering:
1. **Lean external kernels & independent checkers:** `Lean4Lean` and Lean external kernel/checker architectures.
2. **GPU functional/parallel runtimes & circuit evaluators:** `Bend 2`, `NVIDIA GEM` (GPU-accelerated gate-level simulation), `CULS` (GPU logic synthesis/simulation).
3. **E-graphs & equality saturation:** `egg` / `egglog` (and existing GPU/parallel e-graph literature).
4. **Strict distinction:** Separate prior systems that execute already-verified code on GPUs from systems that produce independently checkable proof certificates accelerated by GPUs.

---

## 3. Phased Roadmap (`P1`–`P4`)

### `P1` — Lean Acceleration (Untrusted GPU Search/Eval + Trusted Lean Theorem)
- **Primary benchmark:** Current `CertiMath-HW` KT-2 `Exp24` ([CERTIMATH_FLATTEN_KT2.md](CERTIMATH_FLATTEN_KT2.md)):
  - `7,004` AND gates, `256` blocks of `65,536` input lanes (`2^24` inputs), `526` historical CPU-seconds, `2` ULP bound.
- **Controls & negative controls:**
  - Use `Exp16` and `Rsqrt16` as smaller controls.
  - Retain all negative controls: faulty gates, faulty outputs, port swaps, and malformed AIGER inputs (every planted fault must still be rejected by the trusted checker).
- **Fair baselines (same machine):**
  - Optimized multicore bit-packed CPU evaluator **AND** existing Lean 4 proof checking on the exact same host.
- **Mandatory accounting:**
  - Separate *empirical raw throughput* from *time to the same trusted theorem*.
  - Measure separately: certificate/witness generation, host↔device transfers, certificate size, peak memory (CPU + GPU), trusted checking time, and end-to-end wall time.
- **Compositional certificate test & stop/narrowing rule:**
  - Test whether compact compositional certificates can avoid replaying the full GPU work inside the trusted kernel.
  - **Honest fallback:** If trusted verification time dominates end-to-end wall time, report that explicitly and restrict GPU claims strictly to search, screening, or falsification (not end-to-end verified speedup).

### `P2` — Independent Numerical Prover (Minimal-TCB CPU Checker)
- Build a tiny, deterministic CPU proof checker for:
  - Typed shared DAGs,
  - Fixed-width integer / bit-vector arithmetic,
  - Interval/ball error bounds (e.g., Arb-style or rational dyadic enclosures),
  - Explicit rewrite-rule domain side conditions.
- Cross-check all accepted theorems against Lean 4 (`0` discrepancies).
- Verify rejection of mutated/invalid certificates and document the exact Trusted Computing Base (TCB).
- **Hard invariant:** No new axioms and no unchecked GPU oracle.

### `P3` — Automated Mathematical Discovery & Concrete First Application (`eml-certify`)
- **Reuse existing repo machinery:**
  - Std-only Rust e-graph saturator ([`experiments/eml_math_frontier/rust_egraph/`](../../experiments/eml_math_frontier/rust_egraph/)),
  - EML GPU search & wavefront scheduling ([`eml-core-rs/src/gpu.rs`](../../eml-core-rs/src/gpu.rs), [`eml/compiler_pipeline.py`](../../eml/compiler_pipeline.py)),
  - Law mining and counterexample generation.
  - Export **replayable rewrite proofs with explicit domain guards** (never unguarded equalities).
- **Concrete first application — Coverage-Tracked `eml-certify`:**
  Directly addresses *"is `eml-certify` finding bugs exhaustively?"* across audited repos ([`EML_CERTIFY_VLLM_AUDIT.md`](EML_CERTIFY_VLLM_AUDIT.md), [`EML_CERTIFY_TORCHAO_AUDIT.md`](EML_CERTIFY_TORCHAO_AUDIT.md), [`EML_CERTIFY_LLAMACPP_AUDIT.md`](EML_CERTIFY_LLAMACPP_AUDIT.md)):
  - Track per operation: exact tested domain, dtype, implementation/backend, and oracle.
  - Strictly separate four epistemic coverage tiers in every report:
    1. **Complete finite coverage** (all bit patterns of the stated finite domain),
    2. **Theorem-backed bounds** (e.g., Arb continuum enclosures or `P1`/`P2` checked proofs),
    3. **Sampled tensors** (structured adversarial shapes or random seeds on high-dimensional blocks),
    4. **Unknowns / untested** (e.g., Triton, GPU-only CUDA/CUTLASS, ROCm, Metal, ARM, AVX-512).
  - Model reductions and block quantizers compositionally where possible so multi-dimensional hazards (`1.0 / scale` overflow, `fp16` `d` underflow, `max - min` overflow, `NaN`-swallowing comparisons) can be bounded or falsified systematically rather than only by hand-picked shapes.
  - **Domain-count hygiene (`bf16` correction):** Total `bf16` bit patterns = `65,536`; **finite `bf16` bit patterns (including `+0.0` and `-0.0`) = `65,280`** (`256` non-finite: `±Inf` + `254` `NaN`s). Finite `bf16` values with `|x| <= 65504` total `36,610` (and the `36,608` count cited in the vLLM activation sweep was a restricted `|x| <= 65504` subset, *not* all finite `bf16` values; `llama.cpp` swept all `65,536` `bf16` patterns). For `fp16`, total = `65,536` and finite including `±0.0` = `63,488`.
  - **Epistemic boundary:** Even exhaustive inputs over a finite dtype cannot rule out bugs in the reference oracle itself or in untested implementations/backends.

### `P4` — General Proof Assistant (Strictly Gated)
- Pursue a general proof assistant **only if `P1`–`P3` produce clear quantitative evidence** justifying it.
- Explicit scoping reminder: EML scalar elementary-function expressiveness does not supply dependent types, quantifiers, induction, or proof soundness.

---

## 4. Proposed Exploratory Thresholds *(Targets Only — Not Achieved)*

| Phase / Metric | Proposed Exploratory Threshold | Baseline / Comparison |
|---|---:|---|
| `P1` Raw circuit evaluation throughput | **≥ 10×** | Optimized multicore bit-packed CPU evaluator on the same machine |
| `P1` End-to-end verified proof wall time | **≥ 5×** | Current trusted Lean 4 workflow to the same theorem (including gen + transfer + check) |
| `P3` Useful checked rewrite throughput | **≥ 5×** | Equivalent checked rewrite outputs under current CPU workflow |

*(Failure to clear a threshold does not permit relaxing the trusted checker; instead, narrow the claim per the `P1` fallback rule.)*
