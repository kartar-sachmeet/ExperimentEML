# Reusing mined expressions in formula search

18 December 2026 · [Experiment](../../scripts/mining_feedback.py) · [Per-target results and provenance](mining_feedback.json) · [Tests](../../tests/test_mined_kernels.py)

The decoder can now solve a larger puzzle using pieces found inside other programs. For example, two programs used the same expression for x³. Given numerical samples for x³ − x, the decoder found that subtracting x from the shared piece matched the samples. It still had to check the complete answer.

```mermaid
flowchart TD
    A[Source programs only] --> B[Compile with checked laws]
    B --> C[Mine exact shared expressions]
    C --> D{Internal and shared by two source families?}
    D -->|Yes| E[Freeze pieces and record origin]
    D -->|No| F[Skip]
    E --> G[Add numerical fingerprints to decoder lookup]
    H[Five target samples] --> I[Try joins and wrappers]
    G --> I
    I --> J[Check fresh points and lowered DAG]
    J --> K[Evaluate returned formula on 13 unseen points]
    K -. Separate future proof review .-> B
```

## What changed

[The miner](../../eml/commonalities.py) exposes all ranked exact kernels independently of the display limit. [Selection](../../eml/mined_kernels.py) rejects mixed source and evaluation labels, drops complete source roots, and keeps variable-dependent expressions supported by two or more declared source families. Defaults cap the list at 32 expressions and each expanded prefix at 127 bytes. This bounds expansion during lookup without changing native mining.

[The decoder](../../eml/ir_mitm_decoder.py) adds these pieces after ordinary enumeration. A piece costs one macro call. Its full gate count is still recorded. Duplicates, unavailable variables and nonfinite rows are skipped. Pieces can participate in inverse joins or wrappers. Direct lookups and attempts to reuse the same piece as the target, including multiplication by one, are excluded for that piece. A result carries the source kernel, or `None` for an ordinary candidate. Default searches receive no extra pieces.

## Controlled comparison

The [existing 16 math and 16 physics targets](../../experiments/run_step3_math_and_physics_decoder.py) were evaluated with the same CPU backend, seed 81947 and probe panels in each run. Bank cost controls the ordinary left-side search. Lookup rows include the extra unary fringe and accepted kernels.

| Bank cost | Source | Left rows | Lookup rows | Solved / 32 | Candidates checked |
|---:|---|---:|---:|---:|---:|
| 0 | Baseline | 10 | 97 | 14 | 14 |
| 0 | Compiler fixtures | 10 | 98 | 14 | 14 |
| 0 | Synthetic arithmetic | 10 | 107 | 18 | 18 |
| 1 | Baseline | 470 | 4,349 | 29 | 113 |
| 1 | Compiler fixtures | 470 | 4,349 | 29 | 113 |
| 1 | Synthetic arithmetic | 470 | 4,351 | 30 | 102 |

- The 11 compiler examples exclude four direct benchmark overlaps. Their one eligible kernel yielded no additional solves.
- The 24 synthetic programs place sums, products, ratios and cubes on opposite sides of EML with z. At cost zero the new recoveries were cubic minus x, Weyl phase, Schwarzschild redshift and the Planck mass formula. At cost one only cubic minus x was new. Neither setup lost a baseline solve.
- The decoder sees five search points and uses seven more to verify candidates. After return, a separate check evaluated the recovered DAG at 80 decimal digits on 13 further points against complex double references. Maximum observed relative error was below 1.5 × 10⁻¹⁵. CPU and Vulkan regression tests also exercise the cubic recovery and rejection of a corrupted verification panel.

**Interpretation.** The synthetic source grammar was chosen with knowledge of these benchmarks and includes useful subexpressions by design. The two synthetic families are operand placements. Family labels are supplied by the caller and cannot detect all mathematical equivalences. This is an exploratory reuse experiment on known formulas. It establishes neither new mathematical identities nor generalization to unseen formula families. Numerical results stay out of the proof registry and training sets. Runtime was not benchmarked. The two smaller bank budgets leave room for improvement over baseline. The existing larger-budget benchmark already reports 32/32.

## Run or reuse

Run from the repository root with the release Rust library, pytest, Lake and the local Lean dependencies. The experiment uses the Lean-checked compiler pass. The optional [device timing selector](HARDWARE_FEEDBACK.md) is off to keep the input graph reproducible.

```bash
python -m scripts.mining_feedback > /tmp/mining_feedback.json
python -m pytest -q tests/test_mined_kernels.py tests/test_ir_mitm_decoder.py tests/test_commonalities.py
```

For another workload, pass a training-only report from `compile_and_mine_suite` into the selector. Declare source ancestry and the evaluation split before mining.

```python
from eml.mined_kernels import mine_for_search
from eml.ir_mitm_decoder import Layer2GpuMitmDecoder

pieces = mine_for_search(result["commonalities"], source_families=family_by_model,
                         heldout_families=evaluation_families)
decoder = Layer2GpuMitmDecoder(*search_points, kernels=pieces, backend="cpu_soa")
answer = decoder.decode(search_values, verification_values, *verification_points)
```
