# From a proved law to fewer gates

[Hardware feedback](HARDWARE_FEEDBACK.md) · Pass a representative probe batch to compare both DAGs on CPU or Vulkan before mining.

18 December 2026 · [Compiler](../../eml/compiler_pipeline.py) · [Pass](../../eml/verified_rewrites.py) · [Tests](../../tests/test_verified_rewrites.py)

A law can tell us that two recipes give the same answer. Lean checks that both recipes also work on exactly the same inputs. The compiler then counts how much work the whole kitchen saves, including ingredients already prepared for another dish.

```mermaid
flowchart TD
  A[Seed and learned law books] --> C[Build statements from exact tree bytes]
  B[Selected Lean proofs] --> D[Replay proofs and check both domains under substitution]
  C --> D
  D -->|Failure or unexpected axiom| F[Stop opt-in compilation]
  D -->|Pass| G[Match rules on shared gates]
  H[Lower all eligible output ports] --> G
  G --> I{Fewer distinct gates and no extra levels?}
  I -->|Best improvement| J[Record theorem and costs, update shared graph]
  J -->|Budget remains| G
  J -->|Budget exhausted| K[Schedule and run enabled probes]
  I -->|No improvement| K
  K --> L[Return receipts and mine suite outputs]
```

## Run locally

Use the project Python environment, the pinned Lean toolchain and Lake with mathlib available. Suite mining also needs the native miner. The default path never launches Lean. From the repository root run

```python
from eml import math_ir as ir
from eml.compiler_pipeline import compile_algebraic_program

x, y = ir.var("x"), ir.var("y")
receipt = compile_algebraic_program(x + y, verified_rewrites=True)
print(receipt.rewrite_audit.steps, receipt.schedule)
```

For multiple programs use `compile_and_mine_suite(programs, verified_rewrites=True)`. Read `result["rewrite_audit"]` for the joint trace. Individual suite receipts describe the final ports and have no independent rewrite trace. A program may cost more in isolation when it shares work with another. Existing candidate-law audits remain independent and cannot install a rule.

## Objectives and bounded beam search

Pass `objective=` through `compile_algebraic_program` or `compile_and_mine_suite` (requires `verified_rewrites=True`; recorded in `rewrite_audit.objective`):

- `"gates"` *(default)*: keeps the exact original four-rule greedy pass (`size < gates` and `height <= depth`, budget 128), producing byte-for-byte identical output.
- `"depth"`: minimises `(depth, gates)` using deterministic fixed-budget beam search (`budget=128`, `beam_width=4` on plateaus, `+25%` gate-growth cap), allowing gate-increasing intermediate rewrites that unlock later depth or gate savings.
- `"width=W"` *(positive integer `W`)*: minimises estimated wavefront dispatch steps $\sum_{\ell} \lceil \text{gates\_in\_level}[\ell] / W \rceil$ computed via `schedule_dag_wavefronts` (ties broken by `(depth, gates)`), using the same bounded beam search and `+25%` gate cap.

### Four-rule allowlist vs. adding `EML.Laws.law_32`

- **Original four-rule allowlist (`law_9`, `law_17`, `proposed_law_23`, `proposed_law_43`):** Can lower depth on dedicated graphs — `law_9` cuts depth on six individual programs in the workload (e.g. Tropical max `32 → 24`, Dual jet `30 → 26`) and `CrackedLaws.law_17` cuts depth `6 → 5` even when shared subtrees raise gate count `6 → 7` (accepted by `"depth"` and `"width=64"`, rejected by `"gates"` and `"width=1"`). However, on the **241-gate joint workload**, neither `sin` (depth 40) nor `cos` (depth 36) matches any of the four rules, so joint depth stays at **40** under every objective (`241 → 214` gates, `40 → 40` levels).
- **Fifth Lean-verified rule (`EML.Laws.law_32`, `DEPTH_SOURCES`) + three Lean-verified 3-variable chain-rebalancing templates (`lean/EML/Laws/Rebalance3Var.lean`):**
  - `law_32` hoists a deep subexpression out of a constant-dominated `exp`/`ln` chain, cutting `sin` (`40 → 38`) and `cos` (`36 → 34`).
  - Three new 3-variable (`x, y, z`) symmetric chain-rebalancing theorems (`rebalance_3var_exp_swap`, `rebalance_3var_chain`, `rebalance_3var_sum_outer`) in [Rebalance3Var.lean](../../lean/EML/Laws/Rebalance3Var.lean) replay through the exact same unmodified `checked_i`, `Defined`-equivalence and `ALLOWED_AXIOMS` audit. Each swaps a depth-6 subexpression with a depth-2 subexpression (`-4` levels per match) with exact `Defined` equivalence (`True ↔ True` or `z ≠ 0 ↔ z ≠ 0`). On the 241-gate joint workload (`budget=128`), `rebalance_3var_chain` + `law_32` cut joint depth **`40 → 34` (`-15.0%`)** at `237` gates (`-4` gates vs baseline) under `"depth"` and `"width=64"`. *(Honest budget tradeoff: sharing the fixed 128-trial budget across 8 rules instead of 5 leaves fewer trials for pure gate shrinking on `"width=1"` — `221` vs `212` — and `"width=8"` — `42` vs `41` steps — while `"gates"` keeps the exact 4-rule allowlist and `214` gates unchanged.)*

## Reproduce the comparison

```bash
python -m pytest -qs tests/test_verified_rewrites.py tests/test_compiler_pipeline.py::test_verified_joint_workload
```

Check for skips if Lean is unavailable. The [workload](../../tests/test_compiler_pipeline.py) combines the seven existing compiler examples with eight scalar cases. Rows above the joint result measure each program separately under default `objective="gates"`. All default probes ran without exclusions on this workload.

| Program | Gates before → after | Levels before → after |
|---|---:|---:|
| Phase | 33 → 33 | 26 → 26 |
| Boost | 33 → 33 | 22 → 22 |
| Dual jet | 46 → 42 | 30 → 26 |
| Spinor | 36 → 36 | 25 → 25 |
| Quaternion pair | 56 → 56 | 25 → 25 |
| Rotor | 38 → 38 | 22 → 22 |
| Tropical max | 51 → 43 | 32 → 24 |
| Addition | 30 → 26 | 18 → 14 |
| Subtraction | 38 → 34 | 30 → 26 |
| Multiplication | 8 → 8 | 8 → 8 |
| Division | 8 → 8 | 6 → 6 |
| Square root | 32 → 28 | 19 → 15 |
| Sine | 60 → 60 *(59 under `depth`)* | 40 → 40 *(38 under `depth`)* |
| Cosine | 57 → 57 *(56 under `depth`)* | 36 → 36 *(34 under `depth`)* |
| Nested exp and log inside EML | 5 → 1 | 5 → 1 |
| **All outputs shared (`gates`, 4 rules)** | **241 → 214** | **40 → 40** |

### 241-gate joint workload by objective and hardware width `W`

| Configuration | Rules | Gates | Depth | Peak width | Est. steps `W=1` | Est. steps `W=8` | Est. steps `W=64` | Est. steps `unlimited` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Before (no rewrites) | 0 | 241 | 40 | 10 | 241 | 51 | 40 | 40 |
| `objective="gates"` *(default)* | 4 | 214 | 40 | 10 | 214 | 45 | 40 | 40 |
| 4-rule allowlist (`depth` / `width=*`) | 4 | 214 | 40 | 10 | 214 | 45 | 40 | 40 |
| `objective="depth"` *(5-rule, `law_32` only)* | 5 | 212 | 38 | 11 | 212 | 43 | 38 | 38 |
| `objective="width=8"` *(5-rule, `law_32` only)* | 5 | 212 | 38 | 11 | 212 | **41** | 38 | 38 |
| **`objective="depth"` *(8-rule + 3-var rebalancing)*** | 8 | 237 | **34** | 11 | 237 | 44 | **34** | **34** |
| `objective="width=1"` *(8-rule + 3-var rebalancing)* | 8 | 221 | 40 | 10 | 221 | 46 | 40 | 40 |
| `objective="width=8"` *(8-rule + 3-var rebalancing)* | 8 | 231 | 38 | 10 | 231 | 42 | 38 | 38 |
| **`objective="width=64"` *(8-rule + 3-var rebalancing)*** | 8 | 237 | **34** | 11 | 237 | 44 | **34** | **34** |

All seven accepted `"gates"` steps use `EML.Laws.law_9` (peak width 10, mean gates per level `6.025 → 5.35`, `11.2%` fewer distinct gates). Adding `EML.Laws.law_32` with bounded beam search reduces joint depth `40 → 38`, joint gates `241 → 212` (`-12.0%`), and estimated `W=8` dispatch steps `51 → 41` (all default probes pass without exclusions). These are static schedule counts only — no device dispatch, wall time, memory improvement or backend speedup is claimed until measured on a real backend with `ProfileBatch`.

## What is trusted

- The allowlist selects four rules for `"gates"` (`SOURCES`) and adds `EML.Laws.law_32` (`DEPTH_SOURCES`) for `"depth"` and `"width=W"`. The pass replays their generated declarations from the repository against `EML.Laws.Basic` and `EML.Substitution`. It checks equality on the defined domain and equivalence of definedness for arbitrary tree substitutions and environments. Only standard axioms from `eml.lean_verify.ALLOWED_AXIOMS` are permitted. A missing proof, invalid template, timeout or ambiguous axiom report stops the pass. Keep the local Lean project and its dependencies trusted.
- Receipts include SHA-256 fingerprints of the generated Lean file and local Lean sources plus build configuration, along with the chosen `objective`. Successful checks are cached in memory by source and dependency fingerprint. The proof covers the rules. Python matching, graph replacement, existing lowering, numerical limits and hardware still require separate checks. `receipt.verified` retains its numerical probe meaning.
- The optimizer considers at most 128 matching trials and skips trivial patterns. Under `"gates"` it accepts only strict joint gate reductions without raising maximum depth; under `"depth"` and `"width=W"` it runs deterministic fixed-budget beam search (`beam_width=4` on plateaus) within a `+25%` gate-growth cap and keeps the final DAG only when the chosen objective strictly improves. Adding a theorem requires review of the allowlist, proof replay and tests. The law books remain unchanged.
- Dedicated fixtures exercise `law_9`, the stale conjecture entry `CrackedLaws.law_17` (11 → 6 shared gates), and the learned `proposed_law_23` and `proposed_law_43` in reverse (8 → 7 and 8 → 6). The two learned fixtures exceed numerical limits at the usual probes, so their separate tests compare at x = y = 2 with 100 decimal digits. The negative control `CrackedLaws.law_10` fails the stronger domain obligation.
